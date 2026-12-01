# Ideas: DIVAN (arXiv 2503.08463v1)

All of this is `proposed`; nothing has run. Section numbers refer to the paper.

## Candidates

1. **Tie order inside split values (chosen).** Pattern: assumption ablation. DIVAN splits a frequent value across bins (Section 3.1), and the sort's tie order decides which rows of that value go to which bin. Arms: ties in file order (a stable sort), ties in this machine's numpy default argsort order, ties in a seeded random order, and ties ordered by pickup time (the deliberate choice of Figure 7(c)). Measure: the paper's own recommendation pipeline (Section 7.8) under each arm. Control: two random seeds, which set the noise floor. Cost: one bincount per aggregate, 560 aggregates per arm for 16 dimensions. Why chosen: it tests the binning choice that separates DIVAN from the authors' own independence diagrams, the outcome depends on real data order that nobody has measured, and the paper's next step is better recommendation (Section 9).
2. **Rank-space concentration against the 1/2^13 limit.** Pattern: stated limitation and failure taxonomy. Prediction from the bucket mechanism: random subsets far below 1/2^13 bin almost exactly, while subsets packed into a narrow rank range (one day on pickup time, a drill-down into one image region) show bin errors near 1/(f times 2^13) above the limit. Measure: per-bin population error of histogram binning against sort binning (Section 3.1 as the exact control), and a bucket-load statistic (most rows in any one bucket, divided by the target bin size) as a cheap trigger for falling back to a sort. Not chosen: the core result follows from arithmetic, so an auditor could call it thin; kept as a secondary measure.
3. **Marginal-corrected expectation.** Pattern: verification integration. Replace S = total / B^2 with row total times column total divided by grand total, the expectation the paper already uses for its equal-width comparison (Section 7.7). Prediction: stripes caused by z slices and by uneven approximate bins disappear while x and y interaction remains. Control: the paper's rule on the same counts. Not chosen: it changes what the images mean (conditional rather than marginal independence), which needs the authors' view before it is called a fix.
4. **What the recommendation score rewards.** Pattern: independent oracle. Mean red is total variation from a uniform image with each cell's excess capped at S, so a near one-to-one pair scores about 1/B. Compare the paper's ranking with uncapped total variation and with mutual information from the same counts, by Kendall tau over all groups, and list where near one-to-one pairs land. Not chosen: whether a near one-to-one pair should rank high is a design choice the paper may intend (the flight setup drops one-to-one columns, Section 7.1), so a disagreement does not by itself show a flaw.
5. **Cash tips in the $0 block.** Pattern: documented data semantics. The TLC data dictionary says tip_amount holds card tips only. Split Figure 7's tip against distance image by payment type and check whether the $0 block and the "long trips early in the day" reading of Figure 7(c) hold among card trips alone. Not chosen as the main study: it questions one reading of one figure, which per plan 5.8 would be a sensitive finding with little systems content. Kept as a candidate secondary check.
6. **Equal population against equal width under planted outliers.** Pattern: contradictory evidence. Inject a few extreme values (the paper reports more than 900 negative tips and one tip over $141,000) into real columns and measure how many cells keep their color class under each binning. Not chosen: the paper already shows the qualitative result (Figure 7(b) needed manual cleaning), so the headroom is small.
7. **Insert path under a documented shift.** Pattern: documented shift. Section 3.2 handles small inserts by saving each bucket's first domain value. Build the buckets on January and February 2020 TLC data and insert April 2020 rows, after the COVID drop in trips, then measure bin population error of the new rows against a fresh sort. Not chosen: values outside the old range all land in the edge buckets, which is easy to predict, and the paper scopes the path to small inserts.

## Novelty check

Searched 30 Nov 2026, about 15 minutes. Raw responses are in `private/novelty/`.

- Citing papers of DIVAN: OpenAlex record https://openalex.org/W4414578289 shows 0 citations, and Semantic Scholar's citation list for arXiv:2503.08463 came back empty (its paper-detail endpoint was rate-limited twice). arXiv lists only v1: https://arxiv.org/abs/2503.08463.
- Later work by the authors on DIVAN: none found. Earlier queries by author in this package list SPALM (SIGMOD 2026) as their newest joint paper, on sparse matrices.
- Works citing independence diagrams (https://openalex.org/W152920516): 32 in OpenAlex. Apart from DIVAN, the newest is from 2017 (https://doi.org/10.4018/978-1-5225-2058-0.ch001). The titles are visual data mining and frequent-pattern tools. Titles only; none suggests a study of ties.
- Keyword searches on OpenAlex ("quantile binning ties heatmap visualization", "rank transform ties visualization dependence artifacts"; a third, "tie breaking equal frequency binning", failed with a connection reset) and arXiv ("equi-depth" with visualization; "independence diagram"; "processing-in-memory" with visualization) returned nothing on tie order in equal-population heatmaps. GitHub repository search returned no DIVAN code. Absence from these searches is not proof that no such work exists.

The five closest papers to the chosen idea:

1. Berchtold, Jagadish, Ross, "Independence diagrams: a technique for visual data mining", KDD 1998, https://openalex.org/W152920516 (AAAI copy: https://www.aaai.org/Library/KDD/1998/kdd98-021.php). The predecessor. It keeps each value in one bin and scales the bin's width, so tie order cannot matter there.
2. Berchtold, Jagadish, Ross, "Independence diagrams: a technique for data visualization", J. Electronic Imaging 9(4), 2000, https://doi.org/10.1117/1.1289356. Journal version of the same design.
3. Genest and Nešlehová, "A primer on copulas for count data", ASTIN Bulletin 2007, https://doi.org/10.1017/S0515036100014963. With ties, the copula and rank-based dependence measures are not unique, and the result depends on the tie convention. This is the statistical form of the mechanism.
4. Genest, Nešlehová and Rémillard, "Asymptotic behavior of the empirical multilinear copula process under broad conditions", JMVA 2017, https://doi.org/10.1016/j.jmva.2017.04.002. The multilinear (checkerboard) convention spreads each tied value evenly, which is the average image under a random tie order. It gives the random-order arm a known target.
5. Vartak, Rahman, Madden, Parameswaran and Polyzotis, "SeeDB: efficient data-driven visualization recommendations to support visual analytics", PVLDB 2015, https://doi.org/10.14778/2831360.2831371. Ranks views by deviation from a reference distribution; DIVAN's mean red score is a capped deviation of this kind, which is what the endpoint measures.

For candidates 2 and 7, the nearest work is on approximate histograms and quantile summaries: Poosala et al. 1996 (https://doi.org/10.1145/233269.233342), Karnin, Lang and Liberty 2016 (https://doi.org/10.1109/FOCS.2016.17), Gan et al. 2018 (https://doi.org/10.14778/3236187.3236212) and Manousis et al. 2022 (https://doi.org/10.14778/3551793.3551867). They bound rank error for a summarized population and do not study a global rank histogram reused for arbitrary subsets.

Ideas that already exist become controls: the random tie order is the checkerboard convention (paper 4), and ordering ties by a secondary column is the paper's own Figure 7(c).

## Chosen hypothesis

**Mechanism.** When DIVAN splits a value across several bins, the rows of that value are placed in those bins in tie order. Whatever that order correlates with, such as file position, which may track pickup time, is written into every image that uses the column as an axis.

**Hypothesis.** If tie order is how structure enters the tie blocks, then on the 16-dimension recommendation run of Section 7.8, rebuilt on TLC yellow 2019 data:

- Groups with a heavy-tie axis (one value on at least half the rows) have group scores under file-order ties that differ from their scores under seeded random ties by more than two random seeds differ from each other.
- The top 30 groups under file order include heavy-tie groups that are absent under random order.
- Inside a tie block, the file-order image matches the image of the tie-order key against the same y axis.

If tie order is not the mechanism, or the TLC file order carries no structure, file order and random order tie within the seed-to-seed margin on every group. Ordering ties by pickup time should reproduce whatever file order shows if the files are time-ordered, and should differ from it if they are not.

**Readings told apart.** File order against random order separates "tie order leaks" from "it does not". Pickup-time order against file order separates "the leak is time" from "the leak is some other file structure, such as vendor batches". The numpy default arm shows which reading applies to a plain numpy reimplementation, which is the likeliest default for the paper's argsort. The paper does not say what it used.

**Primary endpoint (proposed).** The number of the top 30 groups that differ between file-order and random-order ties, against the same count for two random seeds. Secondary: paired group score differences for heavy-tie groups, and the correlation between tie-block rows and the tie-key image. PROTOCOL.md fixes the thresholds, the margin and the analysis.

**Setting (proposed).** January 2019 as the development slice. The evaluation month is fixed by a rule at the seal and is not opened before it. Sixteen dimensions from the 2019 yellow schema: pickup and dropoff time, passenger count, trip distance, rate code, store-and-forward flag, pickup and dropoff zone, payment type, fare, extra, MTA tax, tip, tolls, improvement surcharge and total amount. This leaves out the vendor code and the congestion surcharge, which began in February 2019. 128 bins, count aggregates, 4 z partitions of 32 bins, and groups keyed on the unordered pair (x, y). Every choice is ours, because the paper does not list its 16 dimensions.

**Outcomes.** Useful, tie and failure are defined in GAP.md under Outcomes. In short: a gap larger than the seed-to-seed noise that changes which groups a user sees first is useful. A gap inside that noise is a tie. Failing the baseline, or seeds that disagree as much as the arms do, is a failure and is reported as inconclusive.

**Cost estimate.** Five arms (four tie orders plus a second random seed) times 560 aggregates is 2,800 bincounts over a month of rows. This is an estimate from operation counts; nothing has been timed.
