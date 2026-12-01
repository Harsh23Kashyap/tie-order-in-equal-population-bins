# UI-SPEC: tie order in DIVAN's binning

Written on 1 Dec 2026, before any site code. The site presents one study: an independent reimplementation of DIVAN (Kim, Balakumar and Ross, ADMS at VLDB 2025) and a sealed experiment on the order of tied rows. Every number on the page comes from `claims.json`, either as an exact claim sentence or as a claim-bound value in `data.json`.

## Audience and job

- Audience: a database or visualization researcher who knows equal-depth histograms, and who opens the link from a short email. They give the page two minutes.
- Job: within the first screen, see the question, the result with its denominator, the control beside it, and one saved group whose rank moved. Then compare any two tie rules on any of the three months, inspect one group's evidence and download the comparison as a file a bundled checker accepts.
- Not the job: teaching DIVAN from scratch, or selling anything. The paper's own method is summarized in plain terms inside a disclosure.

## Direction (Unslop, five lines)

- Product: a replay of saved results that shows which column pairs DIVAN's recommendation picks under five rules for ordering tied rows.
- Character: exact, procedural, plain-spoken.
- World: DIVAN's own output, count images with red cells for rows over the expected count on a white field, and a sorted column cut into 128 bins.
- Moments: the pair triangle (the 120 column pairs of 16 columns, the recommended 30 drawn in DIVAN red) and the rank ladder of the saved example group.
- Signature: the tie bracket, a small square bracket drawn beside every heavy-tie column name (one value on at least half the rows), wherever a column is named.

## Type pairing

- Archivo, variable, set semi-condensed (font-stretch 80%) at weight 500 to 600, for the page title, section headings and large figures. Its narrow width keeps column-pair names and big counts compact.
- Public Sans, variable, weights 400 and 500 (600 for rare emphasis), for all text, labels and controls.
- Both OFL 1.1, self-hosted from the Fontsource packages (`@fontsource-variable/archivo` 5.3.0, `@fontsource-variable/public-sans` 5.3.0), latin subset only, license files shipped in `public/fonts/`.
- Scale (px): 13 meta, 15 small text, 17 body, 20 lead, 24 section heading, 32 page title on phones, 44 page title on desktop, 56 key figure. Body line height 1.6, headings 1.15. Measure capped at 68ch. No negative tracking below 40px; tabular figures everywhere numbers sit in columns.

## Palette (computed contrast, `palette.json`, checked with `prt contrast`)

Light, the default, an ink ramp tinted toward DIVAN's white image field:

| Role | Hex | Contrast |
|---|---|---|
| Page | #f4f6f9 | |
| Surface | #ffffff | |
| Raised (inputs, chosen segment) | #e9edf3 | |
| Text | #141a26 | 16.09 on page |
| Secondary text | #465163 | 7.41 on page |
| Muted text (meta only) | #5c6679 | 5.34 on page, 4.92 on raised |
| Accent, DIVAN red (selection, recommended cells, primary action) | #b3261e | 6.04 on page, 6.54 on surface, white text on it 6.54 |
| Control border | #7c8697 | 3.68 on surface |
| Kept cell (ink) | #2b3445 | 12.50 on surface |
| DIVAN blue (only in the binning schematic) | #2a5aa0 | 6.84 on surface |

Dark, through `prefers-color-scheme: dark`: page #0d1017, surface #151922, raised #1e2331, text #eceff5 (16.52), secondary #aab1c0 (8.84), muted #8c95a7 (6.32), accent #ff8b7b (8.36 on page, page-colored text on it 8.36), border #6f7a8e (4.06 on surface), kept cell #c4ccd9, blue #8fb4ff.

The accent covers a few percent of the screen: the primary action, the chosen segment's underline, the recommended cells and the one key figure. Entered and kept cells differ in shape as well as color (accent and ink sit only 1.91 apart in light), see Control states.

## Spacing

4 px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64, 96. Controls 44 px tall (segments and buttons), 8 px inside groups, 24 px between groups, 64 px between page sections, 96 px above the first disclosure on desktop. Page padding 24 px on phones, 48 px from 1024 px up, content capped at 1280 px.

## Layout archetype

- First screen: a finding column beside a rank ladder. Left: the question, the finding with its denominator, the control result and the limit that qualifies it, one action ("Compare two tie rules"). Right: the saved example, the group (pickup time, extra), with its rank under three rules drawn on a 120-step ladder and the claim sentences that carry its numbers.
- Then the comparator, full width: the pair triangle on the left (about 60%), the controls, the count of changed groups and the entered and left lists on the right, and the group inspector under the controls. On phones everything stacks in reading order, controls first.
- Then disclosures (`details`): the paper, what we reproduced and how close, the extension experiment, what the application does, methods and limits, evidence (every claim with its label and evidence pointers), sources and licenses.
- Not a bento grid, not a centered hero, no cards in a row.

## Signature visualisation

The pair triangle. The 16 study columns label the rows and columns of the lower triangle of a 16 by 16 grid, so each of the 120 cells is one group (two axis columns, 56 images). Under one rule, the 30 recommended cells are filled in DIVAN red. Comparing rule A with rule B marks each cell as kept, entered or left, so the visitor sees at a glance that the groups leaving under file order sit in the pickup and dropoff time rows. Tie brackets mark the heavy-tie columns on the axis labels. A table alternative lists the same 120 cells.

In a chart box narrower than 614 px (screens under about 696 px wide, and from 1024 to about 1222 px, where the chart shares its row with the lists) the triangle is drawn as its mirror image: cells above the diagonal, each name right-aligned on its diagonal cell with its bracket before it, sized in real pixels from the box width. The last columns have the longest names (improvement surcharge, total amount), and to the right of a phone-width lower triangle they do not fit, while to the left of the mirror image every name fits whole. Names stay at 13 px down to a 390 px phone, 12 px at 360 px and 11 px at 320 px; nothing scrolls sideways. Added on 1 Dec 2026 after the final verification found the lower triangle cut off at its card edge on a 390 px phone.

Second, smaller moment: the rank ladder, 120 positions from first to last with the top-30 cut drawn, and one marker per rule for the selected group. Only the example group's ranks are printed, because only those are claims (C8, C10).

The binning schematic in the paper disclosure shows a sorted column cut into 128 equal-population bins with the 40-bin $0 tip block of January 2019 (C21) and how two tie orders fill that block. It is labelled as a schematic of the rule; only the 40 and 128 are measured. In a box under 560 px it is drawn from the box width, each row label above its bins and the notes under them, so its labels keep 13 px instead of shrinking with a scaled drawing (added on 1 Dec 2026 with the triangle change above).

## Control states

- Month: a segmented radio group (April, July, October 2019). Rule A and rule B: segmented radio groups of five rules; the rule chosen in A is disabled in B and the reverse. Native radio inputs, arrow keys move within a group.
- Group: a native select of the 120 groups, grouped by first column, plus every group name in the entered and left lists is a button that selects it. Clicking a triangle cell also selects it; keyboard users use the select or the lists.
- Triangle cells: not in either top 30 (small hollow dot), kept (solid ink square), entered under B (accent square with an inner surface ring), left under B (dashed accent outline). The selected group gets a 2 px ink frame.
- Buttons: idle, hover (surface step), focus (2 px ink outline, 2 px offset), pressed (scale 0.98), disabled (muted text, no fill).
- Playback: Play, Pause, Reset, Previous, Next, and a step counter in words ("Step two of four").
- Loading: `aria-busy` status line; error: an explained message and a Retry button; storage: preferences (month and rules) read and written in try/catch.

## Motion

- User-started, finite playback: "Step through the rules" walks four comparisons in order, file order to pickup time, pickup time to numpy's default sort, numpy's default sort to the shared random order, and the shared random order to one stream per column, 1.6 s per step, then stops. Pause, Resume, Reset and direct stepping are always there. It pauses when the tab is hidden.
- Cells change fill and outline with a 160 ms color transition, one easing curve, cubic-bezier(0.22, 1, 0.36, 1). No entrance animation, no counters, no scroll effects.
- Reduced motion: the Play button is hidden, stepping is instant and the same four comparisons are listed as text with their counts.
- Print: disclosures open, controls hidden, the triangle prints in its current state.

## Copy tone

Plain sentences with denominators. Claim sentences are used word for word. Months always in the order April, July, October. Limits sit next to the claim they limit: C4 beside C2, C30 beside C15, C31 to C33 in methods and limits. No exclamation marks, no hype words, no trailing periods on labels and buttons. Column names in plain words (pickup time, trip distance, extra), with the TLC field name in the inspector.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (SKILL.md and references signs, tokens, visuals, effects, refs): the five direction lines; one bright element (the triangle) with quiet chrome; weights 400 to 600 and no uppercase tracked labels; the 4 px grid and the single easing curve; the signs audit after the first QA pass (`UNSLOP_REVIEW.md`). The finished dashboard reference informed the restraint: one rich chart, figures with what they compare to.
2. The /ui skill (SKILL.md, fonts.md, ui-spec-contract.md): the token plan and its critique against defaults, the banned palette and the five AI-default looks (this page avoids cream with terracotta and near-black with one acid accent), the font licence route through Fontsource. Its own HTML infrastructure (floating toolbar, page editor, custom cursor, looping decorative SVG) is not used, because the plan requires user-started finite motion and a research page with no editing surface.
3. The handoff's DESIGN_AND_WRITING_BRIEF.md: the opening hierarchy (question, result, a saved example before background), a table alternative for every figure, and a downloadable artifact checked by a bundled tool.
4. The handoff's UI_RESOURCES.md: one approach per need, native controls before a component library, Web Animations or CSS transitions instead of a motion library, computed contrast instead of reading screenshots.

## Distinctness

Registry check with `prt registry-check` against the existing entries: different type pairing, archetype and signature, and the accent is far from every recent accent (see `design-entry.json`).
