# website/

The study's static site: the question and result on the first screen, a comparator of tie rules that replays the sealed run's saved results, and disclosures for the paper, the extension experiment, the application, limits, evidence and sources. Vite and TypeScript, no framework, no backend.

## Build and check

```sh
npm ci                 # Vite 7, TypeScript 5 and the two Fontsource font packages, from package-lock.json
npm run build          # copies fonts, writes public/data.json, type-checks, builds dist/
npm run check          # projection check and site check, both must print PASS
npm run preview        # serves dist/ on 127.0.0.1
```

`npm run build` writes `dist/index.html`, `dist/404.html` and `dist/data.json`. Paths are relative. `SITE_BASE` sets the base path at build time (for example `SITE_BASE=/tie-order/ npm run build`); it defaults to `./`, which works for the QA server and for hosting at a domain root. With a nested base, set it to the absolute path so the 404 page finds its assets from any depth.

## What each part does

- `build/copy_fonts.py`: copies the latin Archivo and Public Sans woff2 files and their OFL texts, unmodified, from `node_modules/@fontsource-variable/` into `public/fonts/`.
- `build/project_data.py`: writes `public/data.json` from validated results only. It stops if `results/extension-validation.json` did not pass, if any file that validation hashed has changed, if a recomputed top 30 differs from `month.json`, if any of the 19 seeds of a random rule gives a different top 30, or if a count the page prints is not a display value of the claim it is bound to.
- `build/check_projection.py`: recomputes ranks, top 30 sets and counts from the month files and compares every field of `dist/data.json`, the claims and the provenance hashes.
- `build/check_site.py`: checks the built pages without the toolkit: every claim sentence matches `claims.json`, every visible number is a display value or on `claims-allow.txt`, internal anchors resolve, no absolute paths, noindex and the footer lines are present.
- `vite.config.ts`: writes each claim sentence into the HTML at build time from `claims.json` (an unknown claim id fails the build).
- `src/`: `main.ts` (state, rendering, export), `triangle.ts` (pair triangle: the lower triangle scaled to wide boxes, its mirror image sized from the box width under 614 px), `strips.ts` (rank strips), `schematic.ts` (binning schematic: a 640-unit drawing scaled to wide boxes, drawn from the box width under 560 px), `playback.ts` (finite stepping that pauses on hidden tabs), `prefs.ts` (storage in try/catch), `data.ts` (loading and shape check), `export.ts` (download with provenance).
- `tools/check_rendered_numbers.mjs`: renders the built page in every month and rule pair and with every group selected (180 views), and fails on any visible number that is not a claims.json display value or on the allow list. It needs Playwright and Chrome: `node website/tools/check_rendered_numbers.mjs <node_modules with playwright>`.
- `tools/check_layout.mjs`: renders the built page at 320, 360, 390, 430, 600, 768, 1024 and 1440 px, and at 200% text on a tablet and 250% on a phone, with the paper disclosure open, and checks the four drawings (pair triangle, both rank strips, binning schematic). It fails if a drawing's box scrolls, a drawing leaves its box, a text is cut, leaves its drawing, renders under 11 px or touches a mark or another text, triangle cells sit under 9 px apart, or the export description gets less than about 30 characters per line where the column has room. It writes `../qa/layout-check.json`. The QA runner skips named scroll regions in its overflow check and does not check the rendered size of text inside a scaled drawing, so this tool covers both. Same requirements: `node website/tools/check_layout.mjs <node_modules with playwright>` (`--dist <dir>` checks another build).
- `tools/check_export.py`: checks a downloaded comparison against the month file it names: both top 30 lists, entered and left groups, the printed count and its claims, the source sha256 and the site's data hash. Run it from anywhere: `python3 website/tools/check_export.py <file>`.

## Numbers on the page

Claim sentences come word for word from `claims.json`. The comparator prints only counts of changed groups, and each count is bound to the claims that state it (`data.json`, `months.<month>.pairs`). Ranks of other groups are drawn on the strips, not printed. The evidence list prints each claim's evidence pointers, which are file paths and JSON pointers from `claims.json`, not result numbers. `claims-allow.txt` holds the venue year and two license version numbers.

## QA

`cd ../../../toolkit/qa && node qa.mjs <package_dir>` with `qa.config.json`; reports land in `../qa/`, with earlier reports kept in `../qa/history/`. The Unslop review of the screenshots is in `UNSLOP_REVIEW.md`, with before and after screenshots in `../qa/unslop/`. `../qa/history/screenshots-stage20-defect/` keeps the three screenshots from before the phone layout fix, and `../qa/history/layout-check-before-fix.json` the layout check of that build.

## Credits

Archivo and Public Sans, SIL Open Font License 1.1. Lucide icons (play, pause, skip back, skip forward, rotate counterclockwise, download), ISC license, paths inlined in `index.html`. Design review method: Unslop by Damir Sokolovsky, CC BY 4.0. See `../THIRD_PARTY_NOTICES.md`.
