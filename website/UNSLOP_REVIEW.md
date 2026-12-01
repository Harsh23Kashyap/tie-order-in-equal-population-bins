# Unslop review of the QA screenshots

Method: Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, commit 620163e, CC BY 4.0), its SKILL.md and the references signs.md, tokens.md, visuals.md, effects.md and refs.md. Done on 1 Dec 2026 after the first QA pass, by opening the screenshots in `qa/screenshots/` as images and going through every group of signs.md. The direction was written before any code (`UI-SPEC.md`), so the review did not stop to wait for a direction answer; the brief said to proceed.

Verdict: light slop, so polish mode. The palette, type pairing, layout and visuals stayed; only the signs below changed.

Screenshots: `qa/unslop/before/` holds the set the review read and `qa/unslop/after/` the set from the QA run after the fixes (the same images as the current `qa/screenshots/`). File names are the QA runner's: `desktop-home.png`, `desktop-expanded.png`, `desktop-dark.png`, `tablet-home.png`, `phone-home.png`, `phone-text-250.png`, `step-group-from-the-select.png`, `step-open-the-paper.png`.

## Signs found in the review set and their fixes

| Sign (signs.md group) | Where, in `qa/unslop/before/` | Fix, visible in `qa/unslop/after/` |
|---|---|---|
| Every chart in several shades of the accent, so nothing leads (Components) | Rank strips in `desktop-home.png` (example card) and `step-group-from-the-select.png`: the top-30 band tinted red, the cut line dashed red, the markers inside the top 30 red | Band in the raised neutral, cut line in the secondary text color, accent only on the markers inside the top 30 |
| High-contrast colored borders (Surfaces and color) | Binning schematic in `desktop-expanded.png`: a 2 px red rectangle around the tie block on both rows | The study's tie bracket, drawn once above the block |
| Every element highlighted (Surfaces and color) | Chosen segments in `desktop-home.png` had a red border and a red underline | Neutral border, red underline only |
| Too many sizes and weights (Type) | 11 font sizes on the page (13, 14, 15, 17, 18, 20, 22, 24, 28, 44 and 56 px) and every heading at weight 600 | 7 sizes (13, 15, 17, 20, 24, 44, 56), with the page title at 32 px on phones; headings at 500, with 600 kept for the page title, the small section labels and the key figures |
| Icons in mixed strokes (Icons) | Playback and download buttons in `desktop-home.png` at stroke 1.75 | One size (18 px) and one stroke (1.5) |
| Arbitrary values (Spacing) | Segment padding 14 px, list gap 10 px, table cell padding 6 px, evidence id margin 6 px | 16, 12, 8 and 8 px, all on the 4 px grid |
| Rows in one list with different heights (Spacing) | Entered and left lists side by side at about 227 px each in `desktop-home.png`, so long group names wrapped and rows took two heights | Lists stacked in one column with one row height |
| Equal cards side by side with the same layout (Components) | The four playback steps in `desktop-home.png` as four bordered cards of equal width | One track split by hairlines; the current step gets a red top rule and the raised fill |
| Text crossed by chart marks (craft, outside signs.md) | `phone-home.png`: on phones the strip labels sit above their lines, and the full-height band and cut line ran through them | Band and cut line drawn per row, below the label |
| Page wider than the screen at 250% text (craft) | `phone-text-250.png`: the lists inside the closed disclosures were 21 to 153 px wider than the phone | Every text grid uses a shrinkable track; the QA overflow check passes |

## Found in the first QA pass, fixed before the review set was saved

The QA runner overwrites its screenshots on every run, so these images are gone; the first reports are kept in `qa/history/`.

- The error message and Retry button showed under a loaded page, because `display: grid` on `.error` and `.app` overrode the `hidden` attribute. The QA checks passed anyway, since they look for the error only when it should appear. Fixed with a global `[hidden] { display: none !important; }`.
- A block about 450 px tall stood empty under the triangle legend while the right column ran on with the lists and the inspector (Spacing, big empty gap). The inspector became its own full-width row.
- Rule names kept their capitals mid-sentence ("Rule A, Shared random order, against rule B, File order") and the first screen said "changed" where the comparator said "differ" (Copy). Rule names are lower case inside sentences, and both places say "of 30 groups differ".
- On phones the rank strip labels were scaled down to about 7 px with the SVG. The strips now take their viewBox from the box width, so labels keep 15 px.
- At 250% text on a phone the page title widened the page by 26 px; long words now break.

## Found after the final verification, fixed afterwards

The fresh verifier read the screenshots of the QA run above and found the first two craft problems below, which the review had missed; the three screenshots that show them are kept in `qa/history/screenshots-stage20-defect/`. The third was found by the QA runner's check for text squeezed into a narrow column, added to the runner after the first QA pass, on the first QA run of the fix (`qa/history/qa-report-2026-12-01T01-11-36-801Z.json`, 48 passed, 1 failed).

| Problem | Where | Fix |
|---|---|---|
| Chart cut at its card edge (craft, text clipped) | `phone-home.png` and `phone-text-250.png`: the pair triangle kept a 560 px minimum width in a 340 px card, so its right part, about 43% of the chart with the names MTA tax to total amount, sat outside the card, behind a sideways scroll that only screen readers were told about. The same happened in every chart box under 560 px, including desktops from 1024 px | Under 614 px the triangle is drawn as its mirror image from the box width, so every name fits whole (13 px on a 390 px phone) |
| Text squeezed beside a button (Spacing) | `tablet-text-200.png`: at 200% text the export description ran in a column about 15 characters wide next to the download button | The description moves under the button when less than 30 characters of line would fit beside it |
| Labels shrunk with their drawing (craft) | The binning schematic in the paper disclosure: its 640-unit drawing was scaled into a 316 px box on a 390 px phone, so its labels rendered at about 6 px | Under 560 px the schematic is drawn from the box width, each row label above its bins and the notes under them, all at 13 px |

`website/tools/check_layout.mjs` now checks all four drawings (the triangle, both rank strips and the schematic) at 10 widths and text sizes: the stage 19 build fails 8 of the 10 cases (`qa/history/layout-check-before-fix.json`) and the fixed build passes 10 of 10 (`qa/layout-check.json`).

## Groups with nothing found

- Landing page and hero: no pill badge, the headline names this study, the first screen is an asymmetric split, one primary action and one quiet link, no social proof.
- Visuals: no filler. The three visuals are the pair triangle and the rank strips (saved results) and the binning schematic (the paper's rule, with the measured 40 of 128 bins).
- Motion: no loops, no entrance motion, transitions on color and transform only, a 0.98 press scale, one easing curve.
- Template look: the neutrals are an ink ramp tinted toward DIVAN's white image field, the accent is DIVAN's red for over-represented cells, and the headline would not fit another product.
- Right to left: not applicable, the page is English only.

## Checklist (from SKILL.md, after the fixes)

- [x] The direction is written and every pass follows it (`UI-SPEC.md`)
- [x] Spacing on the 4 px scale, equal things equal
- [x] Icons, labels and numbers aligned in their columns
- [x] One tinted neutral ramp, three text roles, one accent with enough contrast (`palette.json`, 48 of 48 pairs pass)
- [x] No hue gradients, gradient text, glows, colored shadows or color blobs
- [x] No emoji
- [x] One icon set at one size and stroke
- [x] Weights 400 to 600, no uppercase tracked labels, no italic, no negative tracking on small text
- [x] No exclamation marks, no trailing periods on short strings, no greeting headline, no unverified claims (every number is a claims.json display value)
- [x] Numbers in one format with tabular figures
- [x] Nested radii add up (cards 16, controls 8, tags 4, cells 3)
- [x] Table rows read apart: header, values, selection and focus
- [x] Buttons share the control radius
- [x] The first screen has a real visual (the example group's rank strips), no placeholder
- [x] The first screen is composed as a whole
- [x] No looping or bouncy motion, no animated layout properties
- [x] Template check: with another study's name the page no longer makes sense
