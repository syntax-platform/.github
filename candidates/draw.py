"""A trial. Turns each candidate's drawing data into pictures.

    python candidates/draw.py

Reads every *.json beside this file and writes SVG files into candidates/out/.
The drawing lives in the JSON files: the pixel grids, the colours, where each piece sits
and when the eyes blink. This script only turns that into rectangles. It is throwaway:
after a candidate is chosen, the kept script is written again from a blueprint.

For each banner it writes these files:
    <name>-light.svg, <name>-dark.svg        no background, for the page in that theme
    <name>-on-light.svg, <name>-on-dark.svg  the same on a painted page colour, to show
                                             one theme to a visitor who uses the other
    <name>-small-light.svg, -small-dark.svg  only if the data has "pixel_small": the first
                                             pair drawn with smaller cells, for a narrow screen
For buttons.json it writes <button>-light.svg and <button>-dark.svg for each button.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
OUT = HERE / 'out'
# GitHub's page colour in each theme, read from the live page. Used only by the "on" pictures.
PAGE = {'light': '#ffffff', 'dark': '#0d1117'}
EMPTY = '.'


def stamp(sprite, x, y, scale=1, recolor=None, lip=None):
    """One sprite as {(x, y): colour key}, enlarged, recoloured, with its lip if it has one."""
    width = len(sprite[0])
    for row in sprite:
        if len(row) != width:
            raise ValueError(f'ragged sprite: {row!r} is {len(row)} wide, expected {width}')
    cells = {}
    for row_number, row in enumerate(sprite):
        for column, key in enumerate(row):
            if key == EMPTY:
                continue
            key = (recolor or {}).get(key, key)
            for dy in range(scale):
                for dx in range(scale):
                    cells[(x + column * scale + dx, y + row_number * scale + dy)] = key
    if lip:
        # The lip is the front face of a raised block: a few rows of another colour under the ink.
        for (cx, cy), key in list(cells.items()):
            if key != lip['under']:
                continue
            for drop in range(1, lip['rows'] + 1):
                cells.setdefault((cx, cy + drop), lip['key'])
    return cells


def compose(data, places):
    """Every placed piece on one grid. A later piece covers an earlier one."""
    grid = {}
    for place in places:
        recolor, scale, lip = place.get('recolor'), place.get('scale', 1), place.get('lip')
        if 'text' in place:
            font = data['fonts'][place['font']]
            for index, letter in enumerate(place['text']):
                x = place['x'] + index * place['advance'] * scale
                grid.update(stamp(font[letter], x, place['y'], scale, recolor, lip))
        else:
            grid.update(stamp(data['sprites'][place['sprite']], place['x'], place['y'], scale, recolor, lip))
    return grid


def rects(grid, palette, left, top):
    """Rectangles for a grid, one per run of the same colour along a row."""
    out = []
    for y in sorted({cy for _, cy in grid}):
        xs = sorted(cx for cx, cy in grid if cy == y)
        start = previous = None
        for x in xs + [None]:
            if start is not None and (x is None or x != previous + 1 or grid[(x, y)] != grid[(start, y)]):
                colour = palette.get(grid[(start, y)])
                if colour:  # a key with no colour in this theme is simply not drawn
                    out.append(f'<rect x="{start - left}" y="{y - top}" width="{previous - start + 1}" height="1" fill="{colour}"/>')
                start = None
            if x is not None and start is None:
                start = x
            previous = x
    return out


def blink_style(blink):
    """The eyelids are hidden, and shown for a moment at each time the data names."""
    cycle = blink['cycle_seconds']
    frames = ['0% { opacity: 0 }']
    for shut, opened in blink['closed_seconds']:
        frames.append(f'{shut / cycle * 100:.3f}% {{ opacity: 1 }}')
        frames.append(f'{opened / cycle * 100:.3f}% {{ opacity: 0 }}')
    frames.append('100% { opacity: 0 }')
    return (
        '<style>'
        f'.lid {{ opacity: 0; animation: blink {cycle}s steps(1, end) infinite }}'
        f'@keyframes blink {{ {" ".join(frames)} }}'
        '@media (prefers-reduced-motion: reduce) { .lid { animation: none } }'
        '</style>'
    )


def picture(data, theme, backdrop=False, small=False):
    """One banner as SVG text."""
    palette = data['palettes'][theme]
    grid = compose(data, data['place'])
    lids = compose(data, data['blink']['place']) if 'blink' in data else {}
    margin = data.get('margin', 1) + (data.get('backdrop_margin', 6) if backdrop else 0)
    everything = list(grid) + list(lids)
    left = min(x for x, _ in everything) - margin
    top = min(y for _, y in everything) - margin
    columns = max(x for x, _ in everything) + margin + 1 - left
    rows = max(y for _, y in everything) + margin + 1 - top
    size = data['pixel_small'] if small else data['pixel']
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{columns * size}" height="{rows * size}" '
        f'viewBox="0 0 {columns} {rows}" shape-rendering="crispEdges" role="img" aria-label="{data["label"]}">',
        f'<title>{data["label"]}</title>',
    ]
    if 'blink' in data:
        parts.append(blink_style(data['blink']))
    if backdrop:
        parts.append(f'<rect width="{columns}" height="{rows}" fill="{PAGE[theme]}"/>')
    parts += rects(grid, palette, left, top)
    if lids:
        parts.append('<g class="lid">' + ''.join(rects(lids, palette, left, top)) + '</g>')
    parts.append('</svg>')
    return '\n'.join(parts) + '\n', columns * size, rows * size


def draw_banner(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    for theme in ('light', 'dark'):
        kinds = [('', {}), ('on-', {'backdrop': True})] + ([('small-', {'small': True})] if 'pixel_small' in data else [])
        for tag, options in kinds:
            text, width, height = picture(data, theme, **options)
            name = f'{path.stem}-{tag}{theme}.svg'
            (OUT / name).write_text(text, encoding='utf-8', newline='\n')
            print(f'{name}: {width} by {height}')


def draw_buttons(path):
    """Each button is its label in the button font on a filled block with an edge."""
    data = json.loads(path.read_text(encoding='utf-8'))
    for button in data['buttons']:
        label = button['label']
        text_width = len(label) * data['advance'] - (data['advance'] - 5)
        columns, rows = text_width + 2 * data['pad_x'], data['rows']
        edge, inside = 'e' * columns, 'e' + 'f' * (columns - 2) + 'e'
        block = [edge] + [inside] * (rows - 2) + [edge]
        own = button.get('palettes', {})  # a button may recolour itself, as the main one does
        palettes = {theme: dict(colours, **own.get(theme, {})) for theme, colours in data['palettes'].items()}
        one = dict(data, palettes=palettes, label=label.title(), margin=0, sprites={'block': block}, place=[
            {'sprite': 'block', 'x': 0, 'y': 0, 'recolor': {'e': 'edge', 'f': 'fill'}},
            {'text': label, 'font': 'caps', 'x': data['pad_x'], 'y': (rows - 7) // 2, 'advance': data['advance'], 'recolor': {'k': 'ink'}},
        ])
        for theme in ('light', 'dark'):
            text, width, height = picture(one, theme)
            name = f'button-{button["name"]}-{theme}.svg'
            (OUT / name).write_text(text, encoding='utf-8', newline='\n')
            print(f'{name}: {width} by {height}')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for path in sorted(HERE.glob('*.json')):
        (draw_buttons if path.stem == 'buttons' else draw_banner)(path)
