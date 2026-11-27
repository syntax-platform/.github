<p align="center">
  <a href="https://syntax-platform.github.io/syntax/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/syntax-platform/syntax/main/public/assets/syntax-pixel-banner-dark.png" />
      <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/syntax-platform/syntax/main/public/assets/syntax-pixel-banner-light.png" />
      <img alt="Syntax: Interactive visual math and CS learning platform" src="https://raw.githubusercontent.com/syntax-platform/syntax/main/public/assets/syntax-pixel-banner-dark.png" width="100%" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://syntax-platform.github.io/syntax/"><img src="https://img.shields.io/badge/Launch-Syntax_Stable-456dff?style=for-the-badge&logo=vercel&logoColor=white" alt="Open Syntax Stable" /></a>
  <a href="https://syntax-platform.github.io/syntax-dev/"><img src="https://img.shields.io/badge/Channel-Syntax_Dev-22c55e?style=for-the-badge&logo=githubactions&logoColor=white" alt="Open Syntax Dev" /></a>
  <a href="https://syntax-platform.github.io/syntax-community/"><img src="https://img.shields.io/badge/Directory-Community_Hub-8b5cf6?style=for-the-badge&logo=bookstack&logoColor=white" alt="Community Hub" /></a>
</p>

## Repositories

| Repository | Live Site | Role |
| :--- | :--- | :--- |
| **[`syntax-platform/syntax`](https://github.com/syntax-platform/syntax)** | [syntax-platform.github.io/syntax](https://syntax-platform.github.io/syntax/) | Single source of truth: learner runtime, MPM2D geometry, CS courses, Pen Studio, Sema, and MCP authoring toolkit |
| **[`syntax-platform/syntax-dev`](https://github.com/syntax-platform/syntax-dev)** | [syntax-platform.github.io/syntax-dev](https://syntax-platform.github.io/syntax-dev/) | Dedicated hosting target for automated Nightly and pre-release Dev builds |
| **[`syntax-platform/syntax-community`](https://github.com/syntax-platform/syntax-community)** | [syntax-platform.github.io/syntax-community](https://syntax-platform.github.io/syntax-community/) | Community package catalog, validator CI, and one-click install hub |

## Release Model

- **Nightly / Dev:** Automated pre-releases built from `main` in [`syntax-platform/syntax`](https://github.com/syntax-platform/syntax/releases) and deployed automatically to [Syntax Dev](https://syntax-platform.github.io/syntax-dev/).
- **Stable:** Promoted from the latest verified Nightly build and deployed to [Syntax Stable](https://syntax-platform.github.io/syntax/).