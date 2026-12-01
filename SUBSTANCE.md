# Substance

Written 1 Dec 2026 by the writer stage (stages 12 and 13). Claim ids refer to `CLAIMS.md`.

## What an expert learns

In DIVAN's equal-population binning, which 30 groups the Section 6 score recommends depends on the rule that orders tied rows: on three 2019 NYC taxi months, the 19 seeds of a random rule always agreed on all 30 groups, while keeping ties in file order instead of a random order shared by every column replaced 12 of them in each month (C2, C3, C20).

## Why it is not obvious

- The paper orders tied tips by pickup time on purpose for Figure 7(c), but it never states the order its binning uses by default, and it ranks the recommendation by inspecting images (C32).
- The change is large against the noise and the same in every month: 12 changed groups against 0 between any two seeds, with the same 12 groups entering and the same 12 leaving in April, July and October (C2, C3, C11).
- The rule can move a group past the score of independent columns. With file-order ties, (pickup time, extra) scored 1.31, 1.31 and 1.30, below the 2.09, 2.28 and 2.14 it scored after shuffling removed every dependence between columns, while one random stream per column ranked the same group 2nd, 1st and 1st of 120 (C8, C9).

## Strongest objection

The study shows that the top 30 changes, not that either list is worse. The paper judges its recommendation by looking at the images it returns (Figure 11), and nothing here measures whether file-order ties give a less useful top 30 than random ones. If both lists show equally readable patterns, the change in membership would not matter to a user.

The data answers part of this. For (pickup time, extra), file-order ties put the score below the shuffled null, so under that rule the score rates two related columns below independent ones (C9). Whether a person finds either list more useful is unmeasured, and settling it needs a rater study, which is unrun (C33).

## Other objections

- "Every implementation has to pick a tie order, and the paper uses pickup-time order on purpose." The paper does not state its default, and the measured choice is not minor: between tie rules, 8 to 22 of the 30 groups changed, except file order against pickup time, while seeds of one rule changed 0 (C20).
- "The months and the 16 columns are ours." True. This is an independent reimplementation at one month per run (modes R2 and R4), and the paper's data and dimensions were not tested (C31).
- "p = 0.05 is weak evidence." It is the smallest value a rank test with 19 seeds can return, so it says only that file order ranked first of 20; the size of the effect is 12 groups against 0 (C4).

## Auditor verdict

Accept, not parked as thin. Written 1 Dec 2026 by the stage 17 auditor, a subagent separate from the producers (separate context, not independent replication). Details are in `AUDIT.md`.

- The lesson is not trivial. The paper bins by sort position (Section 3.1), says only "argsort" for its preprocessing (Section 3.2) and orders ties on purpose only in Figure 7(c), so its default tie order is unstated. Against a control that sees the same information, file-order ties changed 12 of the 30 recommended groups in each of three months, while the 171 seed pairs changed 0. The (pickup time, extra) example adds a second lesson: under file-order ties the score put a pair that one random stream per column ranks 2nd, 1st and 1st of 120 below the shuffled null.
- Every number in the sections above matches its source. The auditor recomputed the primary and secondary statistics from the image files alone (`audit/primary-recompute.json`, 0 differences from `analysis.json`) and checked the paper statements against the arXiv source.
- The strongest objection stands as written: nothing measures whether either top 30 is more useful (C33), and the study runs a reimplementation at one month per run because DIVAN's code is unreleased (C31). Both limit what the change means for someone using DIVAN itself. The measured change does not depend on either.
- The sensitive-finding check holds. Figure 11 shows 40 images with no group names, and the paper publishes no tie order and no tie-order result, so nothing here contradicts a published finding.
