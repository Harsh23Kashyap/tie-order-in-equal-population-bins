# Third-party notices

Written at the site stages (14 to 16); the research code's dependencies were added at stage 19. None of the packages below is copied into this repository: each is installed from its own wheel or npm package, under its own license.

## Used by the research code

Installed from wheels by `uv sync --frozen --no-build` (versions pinned in `environment/uv.lock`):

- numpy 2.3.5, Copyright (c) 2005-2025, NumPy Developers, BSD-3-Clause.
- pyarrow 22.0.0, Apache Software Foundation, Apache License 2.0.
- pytest 9.0.1, MIT license, with its dependencies pluggy 1.7.0 (MIT), iniconfig 2.3.1 (MIT), packaging 26.4 (Apache-2.0 or BSD-2-Clause) and Pygments 2.21.0 (BSD-2-Clause).

## Used in the website

- Unslop, by Damir Sokolovsky (https://github.com/heydamir/unslop, commit 620163e), CC BY 4.0. Its skill and references (signs, tokens, visuals, effects, refs) set the design direction and the review in `website/UNSLOP_REVIEW.md`. No Unslop code or image is copied into the site.
- Archivo, Copyright 2020 The Archivo Project Authors (https://github.com/Omnibus-Type/Archivo), SIL Open Font License 1.1. Self-hosted from `@fontsource-variable/archivo` 5.3.0; the license text ships unmodified as `website/public/fonts/LICENSE-Archivo`.
- Public Sans, Copyright 2015 The Public Sans Project Authors (https://github.com/uswds/public-sans), SIL Open Font License 1.1. Self-hosted from `@fontsource-variable/public-sans` 5.3.0; the license text ships unmodified as `website/public/fonts/LICENSE-PublicSans`.
- Lucide icons (lucide-static 1.68.0, https://lucide.dev), ISC license: the play, pause, skip-back, skip-forward, rotate-ccw and download paths are inlined in `website/index.html`.

## Build tools (not shipped in the built site)

- Vite 7.3.8, MIT license, with esbuild 0.28.2 (MIT), Rollup 4.69.1 (MIT) and PostCSS 8.5.34 (MIT) among its dependencies.
- TypeScript 5.9.3, Apache License 2.0.

## QA tools (run locally, not shipped)

- Playwright 1.65.1 (Apache License 2.0), @axe-core/playwright 4.14.1 (MPL 2.0) and Lighthouse 13.6.0 (Apache License 2.0) produced the reports in `qa/`.

## Paper and data

- The paper, "A Data Aggregation Visualization System supported by Processing-in-Memory" by Junyoung Kim, Madhulika Balakumar and Kenneth A. Ross (arXiv 2503.08463v1), CC BY 4.0. The site describes its method in its own words and draws no figure from it.
- NYC TLC yellow taxi trip records: no license is stated, so the site publishes derived counts, ranks and verdicts only.
