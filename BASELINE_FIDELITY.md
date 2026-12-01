# Baseline fidelity: DIVAN reimplementation on TLC yellow, January 2019

Reported, Ours and Tolerance were written on 30 Nov 2026 before any baseline code ran. The Verdict section was added after the run. Section numbers refer to arXiv 2503.08463v1.

## Reported

Every figure below is the paper's own statement. None of them has a measured number behind it except B1 and B3.

- B1, the $0 tip block (Section 7.7, Figure 7(a)). In the tip against trip distance image the $0 tips fill a black block 39 bins high out of 128, which the paper reads as "approximately 30% of riders give no tip". 39 of 128 bins is 30.5%.
- B2, rounded tips as lines (Section 7.7, Figure 7(a)). Rounded tips such as $1, $3 and $5 appear as horizontal lines in the same image.
- B3, the recommendation run (Section 7.8). 16 taxi dimensions, count aggregates, 12 images for every 3-dimensional aggregate by dividing each dimension into 4 partitions, "for a total of 6720 images". C(16,3) = 560 aggregates.
- B4, histogram binning (Section 3.2). Binning through a 2^20 bucket histogram of preprocessed ranks stands in for a full sort. The paper says skew appears only for subsets smaller than 1/2^13 of the preprocessed table and that "small variances in the number of tuples in each bin has little effect on visualizing the patterns". It gives no number for the full table.

## Ours

- Data: one month, the TLC yellow file for January 2019, 110,439,634 bytes, sha256 `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d`. The paper used Kaggle mirrors of the taxi data (its reference [1]) and does not say which months, so its share of $0 tips may come from different years.
- Scale: one month of rows (about 7.7 million, counted in preflight) against the paper's table of about 100 million. This is an R4 scaled-down run.
- Mechanism: an R2 reimplementation in numpy of Section 3.1 (bins of equal population by sorting), the Section 3.2 histogram pseudocode, the Section 5 pixel rule and the Section 6 score. No DIVAN code was released. Bin index follows the pseudocode: rank divided by ceil(rows / 128). HISTO_SIZE is 2^20 = 1,048,576, not the 1,024,576 printed in the pseudocode.
- Dimensions: the 16 named in IDEAS.md, chosen by us because the paper does not list its own: pickup and dropoff time, passenger count, trip distance, rate code, store-and-forward flag, pickup and dropoff zone, payment type, fare, extra, MTA tax, tip, tolls, improvement surcharge and total amount. Rows with a null in any of them are dropped and counted.
- Images: 4 z partitions of 32 consecutive z bins, x and y are the other two dimensions of the aggregate, and S is the image's own total divided by 128^2. Groups are keyed on the unordered pair (x, y), giving 120 groups of 56 images.
- Tie order: B1, B2 and B3 do not depend on tie order, and B4 compares two binnings that share one. B1, B2 and B4 use ties in file order (a stable sort). B3 runs the full image pipeline, so it uses seeded random ties (seed 1, a control arm) and leaves the file-order and numpy-default arms, which carry the hypothesis, unscored on this month.
- Hardware: an Apple M4 Pro laptop CPU, single process. No timing is compared with the paper and no timing is claimed.
- Not attempted: every PIM and 192-thread CPU timing (Sections 7.3 to 7.6), the 32-dimension run, the flight data, and the visual readings of Figures 8 and 9.

## Tolerance

Stated before running:

- B1 mechanism, must hold exactly: the number of tip bins whose majority value is $0 equals round(share of $0 rows times 128) within 1 bin.
- B1 data: the $0 block is 31 to 47 bins high (39 plus or minus 8 bins), that is a $0 share between 24.2% and 36.7%. The band is wide because the paper's months are unknown and the cash share of yellow trips changed across years. Outside it, the mechanism can still pass and the gap is recorded as a data difference.
- B2: each of $1, $3 and $5 is the majority value of at least one tip bin, so that it forms at least one bin-high line.
- B3, exact: 560 aggregates, 6,720 images, 120 groups, 56 images per group, all counted from the run's outputs.
- B4: on the full month, for every one of the 16 dimensions, at most 0.1% of rows fall in a different bin under histogram binning than under the full sort, and no histogram bin's population differs from the sort bin target by more than 1%.

If B1 mechanism, B2, B3 or B4 fails, the reimplementation is wrong or the paper's description is incomplete, and the decision is recorded under Verdict before any design work continues.

## Verdict

Added 30 Nov 2026 after the runs. Every number here comes from an actual local execution on the development month: 7,667,945 rows kept of 7,696,617 (28,672 rows had a null in passenger count, rate code or the store-and-forward flag).

All four checks are within tolerance, so no discrepancy decision is needed.

- B1, within tolerance. $0 tips are 31.43% of rows (2,410,220 rows). 40 of 128 tip bins have $0 as their majority value and 39 bins hold nothing but $0. The paper's block is 39 bins. The share predicts round(0.3143 × 128) = 40 majority bins, so the mechanism check holds exactly, and 40 is inside the 31 to 47 band. 105 negative tips sort below the $0 block. The paper's months are unknown, so the matching 39 says the shares are close, not that the data are the same.
- B2, within tolerance. $1 is the majority value of 8 tip bins (6 of them hold only $1), $2 of 4, $3 of 1 and $5 of 1. $4 and $10 dominate no bin. $3 and $5 each cover less than one bin's worth of rows (0.82% and 0.59%), so their lines are one bin high.
- B3, within tolerance, exact. Each of the four arms of `results/dev/run-001` scored 560 aggregates, 12 images per aggregate, 6,720 images and 120 groups of 56 images, counted from its `images-*.json` file.
- B4, within tolerance. On the full month the histogram puts 384 of 7,667,945 rows (0.005%) in a different bin than the sort, and the largest bin population gap is 6 rows (0.010% of the sort bin of 59,906). The result is the same for all 16 dimensions, because full-table ranks are always 0 to n - 1: with shift 3 every bucket holds 8 ranks.

How the numbers were produced:

- B1, B2 and B4: `scripts/baseline_counts.py`, output `results/baseline/counts-001/baseline_counts.json` (sha256 `bfc4996c40bd57d5dae8314b94b2818f64e3ec2f30577e562df41f555e5de1e2`), receipt exit 0 in 1.1 s. It computes each value's bins from value counts and the histogram bins from the row count, without sorting rows. It ran outside the heavy queue because it takes about a second.
- B3: the dev run's image files, `results/dev/run-001/images-seed1.json` sha256 `b4789eb5e842318bcf6b5144796d46a4b419260b8174b8878cfdea749e87f86e`. The image counts do not depend on the random-arm flaw described in `results/dev/CHECK.md`.
- Unrun: `scripts/run_baseline.py`, which gets the same B1, B2 and B4 by sorting the rows and re-scores B3 under the corrected seed 1 ties. It waited in the heavy queue behind another package's timing job and did not start inside this stage's time box. Exact command, from `toolkit/`:

```
python3 -m prt heavy -- /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' /usr/bin/env -i HOME=/tmp PATH=/usr/bin:/bin <pkg>/environment/.venv/bin/python <pkg>/scripts/with_receipt.py <pkg>/results/baseline/receipts/run-001.json.gz --input <root>/cache/tlc/yellow_tripdata_2019-01.parquet -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_baseline.py --out <pkg>/results/baseline/run-001
```

Preflight facts the protocol needs (`results/preflight/run-001/preflight.json`, sha256 `2429d0b30679336e11e64aa27f0d0a82a36f5551392eee2dcf9a654c3bef1299`): 8 of the 16 dimensions have one value on at least half the rows (passenger count, rate code, store-and-forward flag, payment type, extra, MTA tax, tolls and improvement surcharge). Row position and pickup time have a Spearman correlation of 0.99997, while only 61.6% of adjacent rows are in pickup order, so the file is in time order at the scale of bins but shuffled locally. 537 pickups fall outside January 2019.
