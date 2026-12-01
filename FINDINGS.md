# Findings: tie order inside split values (DIVAN, arXiv 2503.08463v1)

Written 1 Dec 2026, after the sealed run (stage 9), its separate validation (stage 10) and the clean rerun (stage 11). Every number below names the file it comes from. Months are always listed as April, July and October 2019, in that order. Claim ids refer to `CLAIMS.md` and `claims.json`.

DIVAN cuts each column into 128 bins of equal population, so a value that covers many rows fills several bins, and the order of the tied rows decides which of them go into which bin. A group is the 56 images that share the same two axis columns. The Section 6 recommendation ranks the 120 groups by summed image score and shows the top 30.

## Primary result

Question (PROTOCOL.md, C1): when DIVAN spreads one frequent value over several equal-population bins, does the order of the tied rows change which groups its Section 7.8 recommendation ranks first?

On this data it does. With ties kept in file order, 12 of the 30 top-ranked groups differed from the top 30 under random tie orders shared by every column, in each of the three months (D_file = 12, so 24 discordant groups per month; C2). In the control, all 171 pairs of the 19 shared random orders had the same top 30 in every month, with a largest pair difference of 0 groups (C3). Source: `results/extension/run-001/analysis.json#/months/<month>/primary`.

- Rank test: the file arm's mean distance ranked first of the 20 orders (the file arm and 19 seeds) in each month, so p = 0.05. With 19 seeds, 0.05 is the smallest p the test can return, so it says only that the file arm ranked first; the size of the effect is 12 changed groups against 0 between any two seeds (C4).
- Target, fixed before the seal: D_file of at least 3, above every seed pair and p = 0.05, in all three months. It was met in all three, so the overall verdict is "supported" (`analysis.json#/overall_verdict`, C5).
- Precision floor: an effect needs at least 6 discordant groups (D_file of at least 3), and a tie needs every seed pair within 2 groups. Each month had 24 discordant groups and seed pairs at 0, so the result is above the floor and is not inconclusive (C6).
- Group scores: file-order ties moved 119, 118 and 119 of the 120 group scores away from the shared-order mean by more than the tie margin m of 0.0151, 0.0526 and 0.0280, which is 3 times the largest per-group standard deviation across the 19 seeds (C7).

Labels: actual local execution (stage 9); separately implemented local validation, since `results/extension-validation.json` recomputes D_file, p, m and every verdict from the image files (C28); and clean rerun, since `results/rerun.json` found all 129 result files and `analysis.json` byte-identical in a fresh environment (C29).

## One concrete example

These numbers come from an authored diagnostic over the saved outputs, outside the protocol. `scripts/diag_top30_membership.py` wrote `results/extension/diagnostics/top30-membership.json` from the three `month.json` files, whose group scores and top 30 lists the validator checked.

- The group (pickup time, extra) ranked 91st, 91st and 92nd of 120 with file-order ties, 8th, 9th and 11th or 12th under the shared random orders, and 2nd, 1st and 1st under one random stream per column (C8).
- With file-order ties it scored 1.31, 1.31 and 1.30. That is below the 2.09, 2.28 and 2.14 it scored in the shuffled null, which removes every dependence between columns. Under the shared random orders it scored 12.78, 12.73 and 12.69 (C9).
- (pickup time, trip distance) moved the other way: 9th, 5th and 6th with file-order ties against 65th, 65th and 61st under the shared random orders (C10).
- The same 12 groups entered and the same 12 left the top 30 in all three months. 8 of the 12 that left pair pickup or dropoff time with a zone, the fare or extra (C11).

Why this happens was not measured. Our reading, from the binning rule and the score definition, is that inside each tie block file order is close to time order, so a frequent value's bins become time windows and the image of time against that column becomes a thin, nearly one-to-one band. The Section 6 score caps each cell's excess at the expected count, and a band that fills few cells scores low (GAP.md, weakness 4).

## Secondary measures

Descriptive, with p unadjusted, as PROTOCOL.md specifies. No claim of an effect rests on them. The table counts top 30 groups changed, from `analysis.json#/months/<month>/secondary_descriptive` (C12 to C15).

| Comparison | April | July | October |
|---|---|---|---|
| File order against one random stream per column | 14 | 14 | 14 |
| One shared random order against one stream per column (alignment alone) | 20 | 20 | 19 |
| numpy's default sort against one stream per column | 21 | 22 | 21 |
| Pickup-time order against the shared random orders | 12 | 12 | 12 |
| File order against pickup-time order | 0 | 0 | 0 |

- Time reading: file order and pickup-time order gave the same top 30 in all three months, which the protocol reads as "file order acts like time order" (C15). They are still separate outputs. 6,676, 6,659 and 6,665 of the 6,720 image scores differ between them, but their largest group score gap is 0.095, 0.057 and 0.058, against gaps of up to 11.48, 11.42 and 11.39 between the file arm and the shared-order mean (`results/extension/diagnostics/file-vs-pickup.json`, an authored diagnostic whose counts and gaps the validator recomputed; C16).
- Direction: 84 of the 120 groups contain a heavy-tie column (one value on at least half the rows). File-order ties put 70, 69 and 70 of them below the shared-order mean by more than m, and 14, 14 and 13 above it (C17).
- Score floor: under one random stream per column, 119 of 120 groups scored above the shuffled null's highest group score in each month (C18).
- From the authored diagnostic: numpy's default sort changed 8, 9 and 8 of the top 30 against file order, and 17, 15 and 17 against the shared random orders (C19). Across every comparison between two tie rules in this run, the top 30 changed by 8 to 22 groups, except file order against pickup-time order (0). Inside each random family, all 19 seeds gave a single top 30 (C20).

## What failed

- The first development check (run-001, January 2019) met its criteria but exposed a flaw in the random arm: it reused one permutation for every column, which lines up tie blocks across columns. The fix gave each column its own stream, with a unit test, and run-002 met P1 to P3 before the seal (C25, C26). Seed 1's top 30 differed in 17 places between the two runs, and that alignment is why the primary control shares one random order across columns (`results/dev/CHECK.md`, C27).
- run-002 was stopped twice in the heavy queue before it ran on the third attempt (`results/dev/queue-run-002.log`).
- The extension itself had no failed month, no crash and no amendment.
- The heavy-tie set changed between the development month and the evaluation months: 8 of 16 columns in January, 7 in each evaluation month, because `extra` fell below one half. The primary endpoint does not use this set; the heavy-tie counts above do.
- Two measures planned in IDEAS.md were dropped before the seal and have no code or results: the tie-block image match and rank-space concentration against the paper's 1/2^13 limit.

## Limits

- Setting: an independent reimplementation (mode R2) of Sections 3.1, 5 and 6, at one TLC month per run on 16 columns we chose (mode R4). The paper used Kaggle mirrors of the taxi data, about 100 million rows, and does not list its 16 dimensions (C31).
- The paper does not state its tie order, so this study does not say which order DIVAN used, or whether DIVAN's own top 30 would change (C32).
- Grouping: 120 groups assumes that (x, y) and (y, x) form one group, which the paper does not state.
- The time reading cannot tell time order from any other file structure that follows time, because the file and pickup-time orders gave the same top 30 (C30).
- Usefulness is not measured. The study counts which groups enter and leave the top 30, not whether either list is more useful to a person. The paper judges its ranking by inspecting images, and no rater study ran here (C33).
- Validation scope: of the 39 seeded arms per month (38 random orders and the null), only shared1, seed1 and the null were rebuilt from the raw trip files, on 480 sampled images each and only in April; the rest were checked for internal consistency. The pickup and numpy default arms were rebuilt on 480 of 6,720 images per month. The validator and the producer come from the same model family, which gives separate context, not independent replication (C34).
- Hardware: nothing here measures processing-in-memory hardware or speed, and no timing is compared with the paper (C38).
- Data terms: the trip files state no license, so only derived counts, scores and verdicts are published.

## Unrun

- The sort-based baseline cross-check `scripts/run_baseline.py` on January 2019. The exact command is in BASELINE_FIDELITY.md under Verdict. The baseline verdict rests on exact counts (B1, B2 and B4) and on the development run's image counts (B3) (C35).
- A rater study of whether either top 30 is more useful: proposed, unrun, no protocol written.
- Any run on the paper's data, its 32-dimension setting or UPMEM hardware.

## Sensitive-finding check

Not a sensitive finding, and `LOCAL_STATUS.json` records `sensitive_finding: false` with the reason. The paper publishes no list of top 30 groups, no tie order and no tie-order result. Section 7.8 shows images and says the heuristic "successfully produces images that have distinct, interpretable patterns", which this study does not test. The result shows that a detail the paper leaves open changes the recommendation in our setup, so it is framed as a difference in setup and as a question for the authors about which tie order their implementation uses, not as a correction.

## Reproduction checks on the development month

From BASELINE_FIDELITY.md (actual local execution, January 2019, 7,667,945 rows kept), all within the tolerances written before the runs:

- $0 tips are 31.43% of rows and the majority value of 40 of 128 tip bins, 39 of which contain only $0, against the 39-bin block of the paper's Figure 7(a) (C21).
- $1, $3 and $5 are each the majority value of at least one tip bin, the horizontal lines of Figure 7(a) (C22).
- 560 aggregates, 6,720 images and 120 groups of 56 images, the image count the paper reports for Section 7.8 (C23).
- Histogram binning (Section 3.2) put 384 of 7,667,945 rows (0.005%) in a different bin than a full sort (C24).

Discriminating power (run-002, before the seal): 119 of 120 seed 1 groups scored above the null maximum of 2.067, seeds 1 and 2 differed by 0 of the top 30, and pickup-time ties moved 91 of the 92 heavy-tie groups by more than 3 times the seed noise of 0.0099 (`results/dev/run-002/power.json`, C25).

## Data and cost

The evaluation months kept 7,433,493 of 7,475,949, 6,276,460 of 6,310,419 and 7,167,168 of 7,213,891 rows, those with a value in all 16 study columns (C36). Each of the 42 arms per month produced 6,720 images from 560 aggregates (C37). The three month runs took 1,868.1 s, 1,264.6 s and 1,311.6 s in their receipts (4,444.4 s in all), and the clean rerun took 3,473.5 s. These are wall times on a shared laptop and are not compared with anything.
