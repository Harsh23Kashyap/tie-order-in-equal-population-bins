# Claims

Every sentence and number that may appear on the site or in the email, with its evidence label and pointers. `claims.json` holds the same list in machine-readable form, and this file was generated from it. A sentence shown on the site or in the email must match one of these texts exactly, and every number shown must be in some claim's display values or in `website/claims-allow.txt`. Claims marked for the email are drafts for stage 18, which may replace them through this file.

Labels used here, as the package standard defines them: `locally frozen` (fixed in the sealed PROTOCOL.md), `actual local execution` (ran on this laptop), `separately implemented local validation` (recomputed by `validate/`, written apart from the producer code), `clean rerun` (re-run in a fresh environment with identical results), `authored diagnostic` (a script over saved outputs, outside the protocol) and `unrun`. When several apply, the claim shows one and lists the rest.

Pointers are JSON pointers into the named file, or a heading anchor in a markdown file. `analysis.json` means `results/extension/run-001/analysis.json`, and `top30-membership.json` means `results/extension/diagnostics/top30-membership.json`.

## Question and primary result

- C1. When DIVAN spreads one frequent value over several equal-population bins, does the order of the tied rows change which groups its recommendation ranks first?
  Label: locally frozen. Shown in: site. Display values: none.
  Evidence: `PROTOCOL.md#question`; `results/freeze.json`.
- C2. With ties kept in file order, 12 of the 30 top-ranked groups differed from the top 30 under random tie orders shared by every column, in each of April, July and October 2019.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site, email. Display values: 12, 30, 2019.
  Evidence: `analysis.json#/months/2019-04/primary/top30_differ_median`; `analysis.json#/months/2019-07/primary/top30_differ_median`; `analysis.json#/months/2019-10/primary/top30_differ_median`; `results/extension-validation.json#/recomputed/primary_endpoint`; `results/rerun.json#/matched`.
- C3. In the control, all 171 pairs of the 19 shared random tie orders gave the same top 30 in every month, with a largest difference of 0 groups.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 171, 19, 30, 0.
  Evidence: `analysis.json#/months/2019-04/primary/seed_pair_top30_differ_max`; `analysis.json#/months/2019-07/primary/seed_pair_top30_differ_max`; `analysis.json#/months/2019-10/primary/seed_pair_top30_differ_max`; `PROTOCOL.md#analysis-plan`.
- C4. File order ranked first of the 20 tie orders compared in each month, which gives p = 0.05, the smallest value a rank test with 19 seeds can return.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 20, 0.05, 19.
  Evidence: `analysis.json#/months/2019-04/primary/mc_pvalue`; `analysis.json#/months/2019-07/primary/mc_pvalue`; `analysis.json#/months/2019-10/primary/mc_pvalue`; `results/extension-validation.json#/recomputed/months/2019-04/primary/rank_of_test_arm_ties_counted_against`; `results/extension-validation.json#/recomputed/months/2019-07/primary/rank_of_test_arm_ties_counted_against`; `results/extension-validation.json#/recomputed/months/2019-10/primary/rank_of_test_arm_ties_counted_against`.
- C5. The target fixed before any evaluation month was opened (at least 3 changed groups, more than between any two seeds, and p = 0.05) was met in all three months, so the protocol's verdict is supported.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 3, 0.05.
  Evidence: `analysis.json#/overall_verdict`; `analysis.json#/primary_month_verdicts`; `PROTOCOL.md#primary-endpoint`; `results/freeze.json`.
- C6. Each month had 24 discordant groups, above the protocol's floor of 6, and seed pairs that differed by 0, within the limit of 2, so the result is above the precision floor.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 24, 6, 0, 2.
  Evidence: `analysis.json#/months/2019-04/primary/discordant_groups`; `analysis.json#/months/2019-07/primary/discordant_groups`; `analysis.json#/months/2019-10/primary/discordant_groups`; `analysis.json#/months/2019-04/primary/precision_floor_met`; `analysis.json#/months/2019-07/primary/precision_floor_met`; `analysis.json#/months/2019-10/primary/precision_floor_met`; `PROTOCOL.md#analysis-plan`.
- C7. File-order ties moved 119, 118 and 119 of the 120 group scores away from the shared-order mean by more than the tie margin of 0.0151, 0.0526 and 0.0280.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 119, 118, 120, 0.0151, 0.0526, 0.0280.
  Evidence: `analysis.json#/months/2019-04/primary/groups_beyond_margin`; `analysis.json#/months/2019-07/primary/groups_beyond_margin`; `analysis.json#/months/2019-10/primary/groups_beyond_margin`; `analysis.json#/months/2019-04/primary/margin`; `analysis.json#/months/2019-07/primary/margin`; `analysis.json#/months/2019-10/primary/margin`.
- C39. In DIVAN's equal-population binning, which 30 groups the Section 6 score recommends depends on the rule that orders tied rows: on three 2019 NYC taxi months, the 19 seeds of a random rule always agreed on all 30 groups, while keeping ties in file order instead of a random order shared by every column replaced 12 of them in each month.
  Label: clean rerun (also actual local execution, separately implemented local validation, authored diagnostic). Shown in: site. Display values: 6, 30, 2019, 19, 12.
  Evidence: `analysis.json#/months/2019-04/primary/top30_differ_median`; `analysis.json#/months/2019-07/primary/top30_differ_median`; `analysis.json#/months/2019-10/primary/top30_differ_median`; `analysis.json#/months/2019-04/primary/seed_pair_top30_differ_max`; `analysis.json#/months/2019-07/primary/seed_pair_top30_differ_max`; `analysis.json#/months/2019-10/primary/seed_pair_top30_differ_max`; `top30-membership.json#/months/2019-04/distinct_top30_sets`; `SUBSTANCE.md#what-an-expert-learns`.

## Concrete example (authored diagnostic)

- C8. The group (pickup time, extra) ranked 91st, 91st and 92nd of 120 with file-order ties, 8th, 9th and 11th or 12th under the shared random orders, and 2nd, 1st and 1st under one random stream per column.
  Label: authored diagnostic. Shown in: site. Display values: 91, 92, 120, 8, 9, 11, 12, 2, 1.
  Evidence: `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,extra/file/rank`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,extra/file/rank`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,extra/file/rank`; `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,extra/shared/rank_min`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,extra/shared/rank_min`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,extra/shared/rank_min`; `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,extra/shared/rank_max`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,extra/shared/rank_max`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,extra/shared/rank_max`; `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,extra/independent/rank_min`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,extra/independent/rank_min`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,extra/independent/rank_min`.
- C9. With file-order ties that group scored 1.31, 1.31 and 1.30, below the 2.09, 2.28 and 2.14 it scored when shuffling removed every dependence between columns, and against 12.78, 12.73 and 12.69 under the shared random orders.
  Label: authored diagnostic. Shown in: site. Display values: 1.31, 1.30, 2.09, 2.28, 2.14, 12.78, 12.73, 12.69.
  Evidence: `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,extra/file/score`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,extra/file/score`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,extra/file/score`; `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,extra/null/score`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,extra/null/score`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,extra/null/score`; `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,extra/shared/score_mean`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,extra/shared/score_mean`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,extra/shared/score_mean`.
- C10. The group (pickup time, trip distance) moved the other way: 9th, 5th and 6th with file-order ties against 65th, 65th and 61st under the shared random orders.
  Label: authored diagnostic. Shown in: site. Display values: 9, 5, 6, 65, 61.
  Evidence: `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,trip_distance/file/rank`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,trip_distance/file/rank`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,trip_distance/file/rank`; `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,trip_distance/shared/rank_min`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,trip_distance/shared/rank_min`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,trip_distance/shared/rank_min`; `top30-membership.json#/months/2019-04/examples/tpep_pickup_datetime,trip_distance/shared/rank_max`; `top30-membership.json#/months/2019-07/examples/tpep_pickup_datetime,trip_distance/shared/rank_max`; `top30-membership.json#/months/2019-10/examples/tpep_pickup_datetime,trip_distance/shared/rank_max`.
- C11. The same 12 groups entered and the same 12 left the top 30 in all three months, and 8 of the 12 that left pair pickup or dropoff time with a zone, the fare or extra.
  Label: authored diagnostic. Shown in: site. Display values: 12, 30, 8.
  Evidence: `top30-membership.json#/same_groups_moved_in_every_month`; `top30-membership.json#/months/2019-04/file_vs_shared1/entered`; `top30-membership.json#/months/2019-07/file_vs_shared1/entered`; `top30-membership.json#/months/2019-10/file_vs_shared1/entered`; `top30-membership.json#/months/2019-04/file_vs_shared1/left`; `top30-membership.json#/months/2019-07/file_vs_shared1/left`; `top30-membership.json#/months/2019-10/file_vs_shared1/left`.

## Secondary measures (descriptive)

- C12. Against one random stream per column, file-order ties changed 14 of the top 30 in each month.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 14, 30.
  Evidence: `analysis.json#/months/2019-04/secondary_descriptive/file_vs_independent_seeds/top30_differ_median`; `analysis.json#/months/2019-07/secondary_descriptive/file_vs_independent_seeds/top30_differ_median`; `analysis.json#/months/2019-10/secondary_descriptive/file_vs_independent_seeds/top30_differ_median`.
- C13. Sharing one random order across all columns, instead of one stream per column, changed 20, 20 and 19 of the top 30.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 20, 19, 30.
  Evidence: `analysis.json#/months/2019-04/secondary_descriptive/alignment_shared1_vs_independent_seeds/top30_differ_median`; `analysis.json#/months/2019-07/secondary_descriptive/alignment_shared1_vs_independent_seeds/top30_differ_median`; `analysis.json#/months/2019-10/secondary_descriptive/alignment_shared1_vs_independent_seeds/top30_differ_median`.
- C14. numpy's default sort changed 21, 22 and 21 of the top 30 against one random stream per column.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 21, 22, 30.
  Evidence: `analysis.json#/months/2019-04/secondary_descriptive/numpy_default_vs_independent_seeds/top30_differ_median`; `analysis.json#/months/2019-07/secondary_descriptive/numpy_default_vs_independent_seeds/top30_differ_median`; `analysis.json#/months/2019-10/secondary_descriptive/numpy_default_vs_independent_seeds/top30_differ_median`.
- C15. Pickup-time ties changed 12 of the top 30 against the shared random orders in each month and gave the same top 30 as file-order ties, so file order acts like time order here.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 12, 30.
  Evidence: `analysis.json#/months/2019-04/secondary_descriptive/pickup_vs_shared_seeds/top30_differ_median`; `analysis.json#/months/2019-07/secondary_descriptive/pickup_vs_shared_seeds/top30_differ_median`; `analysis.json#/months/2019-10/secondary_descriptive/pickup_vs_shared_seeds/top30_differ_median`; `analysis.json#/months/2019-04/secondary_descriptive/time_reading/top30_file_vs_pickup_differ`; `analysis.json#/months/2019-07/secondary_descriptive/time_reading/top30_file_vs_pickup_differ`; `analysis.json#/months/2019-10/secondary_descriptive/time_reading/top30_file_vs_pickup_differ`.
- C16. The file and pickup-time arms are separate outputs, with 6,676, 6,659 and 6,665 of 6,720 image scores different, but their largest group score gap is 0.095, 0.057 and 0.058, against up to 11.48, 11.42 and 11.39 between the file arm and the shared-order mean.
  Label: authored diagnostic (also separately implemented local validation). Shown in: site. Display values: 6,676, 6,659, 6,665, 6,720, 0.095, 0.057, 0.058, 11.48, 11.42, 11.39.
  Evidence: `results/extension/diagnostics/file-vs-pickup.json#/months/2019-04/images_with_different_score`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-07/images_with_different_score`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-10/images_with_different_score`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-04/images`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-07/images`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-10/images`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-04/group_score_max_abs_diff_file_vs_pickup`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-07/group_score_max_abs_diff_file_vs_pickup`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-10/group_score_max_abs_diff_file_vs_pickup`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-04/group_score_max_abs_diff_file_vs_shared_mean`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-07/group_score_max_abs_diff_file_vs_shared_mean`; `results/extension/diagnostics/file-vs-pickup.json#/months/2019-10/group_score_max_abs_diff_file_vs_shared_mean`; `results/extension-validation.json#/checks/83`.
- C17. Of the 84 groups with a heavy-tie column, file-order ties put 70, 69 and 70 below the shared-order mean by more than the margin, and 14, 14 and 13 above it.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 84, 70, 69, 14, 13.
  Evidence: `analysis.json#/months/2019-04/primary/heavy_groups_beyond_margin`; `analysis.json#/months/2019-07/primary/heavy_groups_beyond_margin`; `analysis.json#/months/2019-10/primary/heavy_groups_beyond_margin`; `results/extension-validation.json#/checks/22`; `results/extension-validation.json#/checks/52`; `results/extension-validation.json#/checks/76`.
- C18. Under one random stream per column, 119 of 120 groups scored above the shuffled null's highest group score in each month.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 119, 120.
  Evidence: `analysis.json#/months/2019-04/secondary_descriptive/seed1_groups_above_null_max`; `analysis.json#/months/2019-07/secondary_descriptive/seed1_groups_above_null_max`; `analysis.json#/months/2019-10/secondary_descriptive/seed1_groups_above_null_max`.
- C19. Against file order, numpy's default sort changed 8, 9 and 8 of the top 30, and against the shared random orders it changed 17, 15 and 17.
  Label: authored diagnostic. Shown in: site. Display values: 8, 9, 30, 17, 15.
  Evidence: `top30-membership.json#/months/2019-04/top30_missing/numpy_default/file`; `top30-membership.json#/months/2019-07/top30_missing/numpy_default/file`; `top30-membership.json#/months/2019-10/top30_missing/numpy_default/file`; `top30-membership.json#/months/2019-04/top30_missing/numpy_default/shared1`; `top30-membership.json#/months/2019-07/top30_missing/numpy_default/shared1`; `top30-membership.json#/months/2019-10/top30_missing/numpy_default/shared1`.
- C20. Across five tie rules (file order, pickup time, numpy's default sort, one shared random order, one random stream per column), every pair changed 8 to 22 of the top 30 groups except file order against pickup time, which changed 0, while the 19 seeds inside each random rule always gave the same top 30.
  Label: authored diagnostic. Shown in: site. Display values: 8, 22, 30, 0, 19.
  Evidence: `top30-membership.json#/months/2019-04/top30_missing`; `top30-membership.json#/months/2019-07/top30_missing`; `top30-membership.json#/months/2019-10/top30_missing`; `top30-membership.json#/months/2019-04/distinct_top30_sets`; `top30-membership.json#/months/2019-07/distinct_top30_sets`; `top30-membership.json#/months/2019-10/distinct_top30_sets`.

## Reproduction and development checks (January 2019)

- C21. On the January 2019 data, $0 tips were 31.43% of rows and the majority value of 40 of 128 tip bins, 39 of which contain only $0, against the 39-bin block in the paper's Figure 7(a).
  Label: actual local execution. Shown in: site. Display values: 2019, 0, 31.43, 40, 128, 39, 7.
  Evidence: `results/baseline/counts-001/baseline_counts.json#/B1/zero_tip/share`; `results/baseline/counts-001/baseline_counts.json#/B1/zero_tip/majority_bins`; `results/baseline/counts-001/baseline_counts.json#/B1/zero_tip/full_bins`; `BASELINE_FIDELITY.md#reported`; `BASELINE_FIDELITY.md#verdict`.
- C22. $1, $3 and $5 tips were each the majority value of at least one tip bin, which gives the horizontal lines of Figure 7(a).
  Label: actual local execution. Shown in: site. Display values: 1, 3, 5, 7.
  Evidence: `results/baseline/counts-001/baseline_counts.json#/B2/values/1/majority_bins`; `results/baseline/counts-001/baseline_counts.json#/B2/values/3/majority_bins`; `results/baseline/counts-001/baseline_counts.json#/B2/values/5/majority_bins`; `BASELINE_FIDELITY.md#verdict`.
- C23. Each arm produced 560 aggregates, 6,720 images and 120 groups of 56 images, the image count the paper reports for its Section 7.8 run.
  Label: actual local execution (also separately implemented local validation). Shown in: site. Display values: 560, 6,720, 120, 56, 7.8.
  Evidence: `BASELINE_FIDELITY.md#verdict`; `results/extension-validation.json#/checks/17`; `results/extension-validation.json#/checks/47`; `results/extension-validation.json#/checks/71`.
- C24. Histogram binning (Section 3.2) put 384 of 7,667,945 rows (0.005%) in a different bin than a full sort.
  Label: actual local execution. Shown in: site. Display values: 3.2, 384, 7,667,945, 0.005.
  Evidence: `results/baseline/counts-001/baseline_counts.json#/B4_any_dimension/rows_in_other_bin`; `results/baseline/counts-001/baseline_counts.json#/input/rows_kept`; `BASELINE_FIDELITY.md#verdict`.
- C25. Before the seal, a development run on January 2019 met all three power criteria: 119 of 120 groups scored above the highest null group score (2.067), two seeds differed by 0 of the top 30, and pickup-time ties moved 91 of 92 heavy-tie groups by more than 3 times the largest seed-to-seed change (0.0099).
  Label: actual local execution (also separately implemented local validation). Shown in: site. Display values: 2019, 119, 120, 2.067, 0, 30, 91, 92, 3, 0.0099.
  Evidence: `results/dev/run-002/power.json#/checks/P1_groups_above_null_max`; `results/dev/run-002/power.json#/null_max_group_score`; `results/dev/run-002/power.json#/checks/P2_top30_seed1_vs_seed2_differ`; `results/dev/run-002/power.json#/checks/P3_heavy_groups_shifted_beyond_3x_seed_noise`; `results/dev/run-002/power.json#/heavy_tie_groups`; `results/dev/run-002/power.json#/seed_noise_max_abs_group_delta`; `results/dev/run-002/power.json#/design_discriminates`; `results/extension-validation.json#/recomputed/dev_run_002`.
- C26. The first development run exposed a flaw, a random arm that reused one permutation for every column and so lined up tie blocks across columns, which was fixed with one random stream per column and checked again before the seal.
  Label: actual local execution. Shown in: site. Display values: none.
  Evidence: `results/dev/CHECK.md#outcome-of-run-001-first-attempt-kept-as-run`; `results/dev/run-001/power.json`; `tests/test_tiebin.py`.
- C27. Seed 1's top 30 differed in 17 places between the flawed run and the fixed run, while two seeds inside each run differed in 0, which is why the main control shares one random order across all columns, as file order does.
  Label: actual local execution. Shown in: site. Display values: 1, 30, 17, 0.
  Evidence: `results/dev/CHECK.md#outcome-of-run-002`; `PROTOCOL.md#control`.

## Validation and rerun

- C28. A separately written validator rebuilt the file arm's 6,720 image scores per month from the raw trip files with a largest difference of 0, passed 90 of 90 checks and rejected 10 of 10 planted corruptions.
  Label: separately implemented local validation. Shown in: site. Display values: 6,720, 0, 90, 10.
  Evidence: `results/extension-validation.json#/passed`; `results/extension-validation.json#/checks`; `results/extension-validation.json#/corruption_tests`; `results/extension-validation.json#/checks/23`; `results/extension-validation.json#/checks/53`; `results/extension-validation.json#/checks/77`.
- C29. A clean rerun in a fresh environment reproduced all 129 result files and the analysis byte for byte.
  Label: clean rerun. Shown in: site. Display values: 129.
  Evidence: `results/rerun.json#/matched`; `results/rerun.json#/notes/2019-04: byte-identical result files (of 43)`; `results/rerun.json#/notes/2019-07: byte-identical result files (of 43)`; `results/rerun.json#/notes/2019-10: byte-identical result files (of 43)`; `results/rerun.json#/notes/analysis.json byte-identical`; `results/rerun.json#/max_abs_float_difference`.

## Data and design

- C36. The study used TLC yellow taxi trips for April, July and October 2019, keeping the 7,433,493, 6,276,460 and 7,167,168 rows that have a value in all 16 study columns.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 2019, 7,433,493, 6,276,460, 7,167,168, 16.
  Evidence: `analysis.json#/months/2019-04/rows_kept`; `analysis.json#/months/2019-07/rows_kept`; `analysis.json#/months/2019-10/rows_kept`; `results/extension/inputs-eval.json`; `results/rerun.json#/source_rehash`.
- C37. Each month ran 42 arms (file order, numpy's default sort, pickup time, 19 shared random orders, 19 with one random stream per column and a shuffled null), and each arm scored 6,720 images from 560 three-column count aggregates.
  Label: actual local execution (also locally frozen). Shown in: site. Display values: 42, 19, 6,720, 560.
  Evidence: `PROTOCOL.md#methods`; `results/extension/run-001/2019-04/month.json#/arms`; `results/extension/run-001/2019-07/month.json#/arms`; `results/extension/run-001/2019-10/month.json#/arms`.

## Limits and unrun work

- C30. Because file order and pickup-time order gave the same top 30, this study cannot tell time order apart from any other structure in the file that follows time.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: site. Display values: 30.
  Evidence: `analysis.json#/months/2019-04/secondary_descriptive/time_reading/top30_file_vs_pickup_differ`; `analysis.json#/months/2019-07/secondary_descriptive/time_reading/top30_file_vs_pickup_differ`; `analysis.json#/months/2019-10/secondary_descriptive/time_reading/top30_file_vs_pickup_differ`.
- C31. This is an independent reimplementation of the paper's binning, pixel rule and score, run on one month of 2019 NYC taxi trips at a time with 16 columns we chose, not on the paper's data or in its setting.
  Label: locally frozen. Shown in: site. Display values: 2019, 16.
  Evidence: `PROTOCOL.md#question`; `PROTOCOL.md#data`; `BASELINE_FIDELITY.md#ours`.
- C32. The paper does not state its tie order, so this study does not show which order DIVAN uses or whether DIVAN's own top 30 would change.
  Label: locally frozen. Shown in: site, email. Display values: 30.
  Evidence: `PROTOCOL.md#question`; `GAP.md#weakness`; `READ_COVERAGE.json`.
- C33. The study counts which groups enter and leave the top 30, not whether either list is more useful to a person, and no rater study was run.
  Label: unrun. Shown in: site. Display values: 30.
  Evidence: `FINDINGS.md#limits`; `FINDINGS.md#unrun`.
- C34. The validator rebuilt 3 of the 39 seeded arms from the raw trip files, on 480 sampled images each and only in April, and it comes from the same model family as the code it checks, so it gives separate context, not independent replication.
  Label: separately implemented local validation. Shown in: site. Display values: 3, 39, 480.
  Evidence: `results/extension-validation.json#/notes/image_reference`; `results/extension-validation.json#/notes/blindness`; `results/extension-validation.json#/recomputed/seeded_readings`; `results/extension-validation.json#/checks/26`; `results/extension-validation.json#/checks/27`; `results/extension-validation.json#/checks/28`.
- C35. The sort-based baseline cross-check on January 2019 is unrun, and its exact command is in BASELINE_FIDELITY.md.
  Label: unrun. Shown in: site. Display values: 2019.
  Evidence: `BASELINE_FIDELITY.md#verdict`; `scripts/run_baseline.py`.
- C38. The paper reports that its processing-in-memory version computed int aggregates on the taxi data 45% to 64% faster than a 192-thread CPU server at 16 or more dimensions, and this study does not test hardware or speed.
  Label: unrun. Kind: paper-reported, not tested here. Shown in: site. Display values: 45, 64, 192, 16.
  Evidence: `GAP.md#demonstrated`; `READ_COVERAGE.json`.

## Email sentences

- E1. I reimplemented the binning, pixel rule and recommendation score from your DIVAN paper (ADMS 2025) and tested one detail the paper leaves open: the order of tied rows inside a frequent value's bins.
  Label: actual local execution. Shown in: email. Display values: 2025.
  Evidence: `PROTOCOL.md#question`; `SELECTION.md`; `src/tiebin/binning.py`.
- E2. On three months of 2019 NYC taxi trips, keeping ties in file order changed 12 of the top 30 groups against random tie orders shared by every column, while 19 random seeds always agreed on all 30.
  Label: clean rerun (also actual local execution, separately implemented local validation). Shown in: email. Display values: 2019, 12, 30, 19.
  Evidence: `analysis.json#/months/2019-04/primary/top30_differ_median`; `analysis.json#/months/2019-07/primary/top30_differ_median`; `analysis.json#/months/2019-10/primary/top30_differ_median`; `analysis.json#/months/2019-04/primary/seed_pair_top30_differ_max`; `analysis.json#/months/2019-07/primary/seed_pair_top30_differ_max`; `analysis.json#/months/2019-10/primary/seed_pair_top30_differ_max`.
