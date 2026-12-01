# Gap: DIVAN (arXiv 2503.08463v1)

Kim, Balakumar and Ross, "A Data Aggregation Visualization System supported by Processing-in-Memory", ADMS at VLDB 2025. Every statement about the paper below cites its section; nothing here has been run.

## Demonstrated

What the method is:

- Binning (Section 3.1). Each dimension is cut into B bins of equal population by sorting. A value that covers 30% of rows gets about 30% of the bins, so one value can span several bins. Independence diagrams, the authors' earlier design (references [8, 9]), never split a value and instead widen its bin.
- Approximate binning (Section 3.2). Preprocessing stores each row's rank in every dimension once. At query time the top 20 bits of the rank index a histogram of 2^20 buckets, which is re-binned into 128 bins. The paper's own limit: "we encounter skew when using subsets of the dataset are smaller than 1 / 2^13th of the preprocessed dataset", which it calls minor because 1/2^13 of 100M rows "is only 12k rows, at which point one can quickly sort the rows directly".
- Aggregates (Section 4). Every GROUP BY over three of N binned dimensions, C(N,3) arrays of B^3 cells, computed on a CPU with a loop order that gives each thread its own aggregate, or on UPMEM processing-in-memory with an assignment that sends each row to N of the DPUs.
- Pixel rule (Section 5). A cell with value v is blue with intensity 1 - v/S when v <= S and red with intensity min(1, v/S - 1) when v > S, where S is the total divided by B^2. Red saturates at twice the expected value.
- Recommendation (Section 6). An image's score is its mean red value. Images that share x and y form a group, groups are ranked by summed score, and the user sees the top n images of the top m groups.

What the evidence is:

- Timing (Sections 7.3 to 7.6), on a UPMEM server with 2,048 usable DPUs against a server with two Xeon Platinum 8488C CPUs and 192 threads. On the taxi data with 16 or more dimensions, asynchronous PIM was 45% to 64% faster for int, 28% to 30% for float and 31% to 53% for double aggregates. At 8 dimensions it was 25% to 41% slower. On the flight data it was 25% to 49% faster at 16 or more dimensions and 44% to 69% slower at 8. The 32-dimension taxi run took about 73 seconds for 4,960 aggregates (the abstract says "about a minute"). On the CPU, 32 and 64 bins ran about 11 and 6 times faster than 128 bins, which the paper ties to the 2 MiB L2 cache. DPU count scaled time nearly in proportion over 512, 1,024 and 2,048 DPUs. Two aggregate partitions gave about 13% on the CPU; four gave nothing.
- Visual claims (Sections 7.7 and 7.8), shown as images and judged by inspection. In Figure 7(a) the $0 tips fill a black block 39 bins high out of 128, read as "approximately 30% of riders give no tip", and rounded tips such as $1, $3 and $5 appear as horizontal lines. Figure 7(c) orders tied tips by pickup time and reads an "over-representation of $0 tips for long trips early in the day". Figure 8 shows a weaker delay pattern for 2020 flights. Figure 9 shows long Manhattan trips starting in lower Manhattan at the start and end of the day. Figure 11 shows one image from each of the top 30 and bottom 10 groups built from 6,720 images over 16 taxi dimensions (C(16,2) = 120 groups if (x, y) and (y, x) count as one group, and the paper does not say whether they do). The paper says the ranking "successfully produces images that have distinct, interpretable patterns". No measure, user study or second rater backs the visual claims.

Assumptions the claims rest on: count aggregates, so that S is the expected cell value when x and y are independent and both marginals are uniform; preprocessing done once over the full table; analysed subsets no smaller than 1/2^13 of it; that "small variances in the number of tuples in each bin has little effect on visualizing the patterns" (Section 3.2, asserted, not measured); taxi and flight data from Kaggle mirrors (references [1, 2]).

## Reproducible here

An R2 reimplementation of exact and histogram binning, the pixel rule and the recommendation score, scaled down (R4) to one or a few monthly TLC yellow files from 2019 on this laptop's CPU. Section 7.8's 16-dimension count is cheap at that scale: 560 aggregates of 128^3 counts, one bincount each, about 8 MiB per aggregate held one at a time (arithmetic, not measured). numpy is not installed in the system Python, so the environment stage must create a venv first.

Candidate baseline checks, each tied to a reported figure:

- The share of $0 tips and the number of bins it fills (39 of 128 in Figure 7(a)).
- The rounded-tip lines and the zero-tip block in a tip against distance image.
- The image count of the recommendation run: 16 dimensions, 12 images per aggregate, 6,720 images.
- Histogram binning against sort binning on a full month, where the paper expects close agreement.

Out of reach: every PIM timing (needs UPMEM hardware), the 192-thread CPU timings, and the full 32-dimension, 100-million-row setting, which needs about 10.4 billion counts or about 41 GB at four bytes each (Section 7.4). Timings from this shared laptop will not be claimed. The paper's 16 dimensions are not listed, so ours will be a stated choice from the 2019 schema, not a copy.

## Weakness

1. Tie order is unspecified, and it decides what fills a split value's bins. Sections 3.1 and 3.2 assign bins by sort position, and a frequent value spans several bins, so which rows of that value land in which bin depends on how the sort orders equal values. The paper does not say which order it used. Several TLC yellow columns are likely to be dominated by one value: the data dictionary describes an MTA tax "automatically triggered based on the metered rate in use", an improvement surcharge "assessed trips at the flag drop", rate codes with 1 for the standard rate, and a store-and-forward flag. Their value shares are not measured yet. For a column where one value covers most rows, most of the 128 bins hold that value, and the column's axis then shows whatever its tie order correlates with. If ties keep file order and the file is roughly time-ordered, an image labelled with a constant surcharge would show time structure. This works against the paper's coherence requirement, that an image be readable "even without looking at the identity of the dimensions". The paper uses the effect on purpose in Figure 7(c), ordering tied tips by pickup time, but never says what the default order puts there. Independence diagrams avoid the question by not splitting values.
2. The 1/2^13 limit is stated as a row count, but the mechanism is bucket width. With 2^20 buckets and 128 bins, each bin spans 2^13 buckets of the full rank space. A subset spread across the rank space puts few rows in any bucket and should bin almost exactly well below 1/2^13. A subset packed into a narrow rank range, such as one day binned on pickup time, can only be cut at bucket edges. For such a packed subset holding a fraction f of the rows, each bin spans about f times 2^13 full buckets, so bin counts can be off by about 1/(f times 2^13) of a bin, about 12.5% at f = 2^-10, eight times above the stated limit (arithmetic, not run).
3. The expectation S = total / B^2 assumes uniform marginals. That holds for counts over the whole table with exact bins. It fails for a z slice, where the x and y marginals shift with z, for approximate bins whose populations are uneven, and for sum aggregates such as fare amount. In those cases marginal shifts show up as red and blue stripes that look like x and y interaction.
4. The recommendation score is a capped excess. Mean red equals the sum over over-represented cells of min(v - S, S), divided by the total: total variation from a uniform image with each cell's excess capped at S. A near one-to-one dependency fills about B of the B^2 cells, so it scores about 1/B, which is of the same order as the noise score of an independent image at these cell counts (arithmetic, not run). The bottom row of Figure 11 includes a thin red diagonal on blue. The paper evaluates the ranking only by showing it.
5. The $0 tip reading mixes two groups. The data dictionary says tip_amount "is automatically populated for credit card tips. Cash tips are not included." The 39-bin block in Figure 7(a) therefore holds cash trips as well as card trips with no tip, and the Figure 7(c) pattern may reflect when people pay cash rather than when they skip tips.
6. Pseudocode details: HISTO_SIZE = 1024576 is commented as 2^20, which is 1048576. ceil(num_tuples / bins) leaves trailing bins empty for small subsets: 1,000 rows fill bins 0 to 124 of 128. shift = idx_bits - 20 goes negative below 2^20 rows. Algorithm 3 loops i over 0..N. No code is released to settle these.

## Prior work

Does the paper or later work already test the chosen idea (weakness 1)? Not that this search found. Details and links are in IDEAS.md.

- The DIVAN paper itself names secondary attributes as a way to use tie order on purpose (Figure 7(c)) and does not examine the default.
- No citing paper: OpenAlex lists 0 citations of the arXiv record on 30 Nov 2026, and Semantic Scholar's citation list for it is empty. arXiv shows only v1.
- Independence diagrams (1998, 2000) have 32 citing works in OpenAlex, and the newest before DIVAN is from 2017. Their titles are about visual data mining tools, and none suggests a study of ties. Full texts were not read.
- Statistics has studied the issue for rank-based dependence. Genest and Nešlehová (2007) show that ties make the copula of count data non-unique, and the multilinear (checkerboard) copula spreads each tied value evenly over its range, which is what a random tie order gives on average (Genest, Nešlehová and Rémillard, 2017). That work supports the mechanism but says nothing about visualization systems or ranked image lists.
- SeeDB (Vartak et al., 2015) ranks views by deviation from a reference distribution, and DIVAN's score is a capped deviation of that kind. Approximate equi-depth histograms and quantile summaries (Poosala et al., 1996; Karnin, Lang and Liberty, 2016; Gan et al., 2018; Manousis et al., 2022) bound rank error for a summarized population. They bear on weakness 2, not on ties.

## Outcomes

For the chosen hypothesis (IDEAS.md), with exact thresholds to be fixed in PROTOCOL.md before the evaluation month is opened:

- Useful: file-order ties and seeded random ties give results that differ by more than the seed-to-seed spread on the evaluation month. Group scores for groups with a heavy-tie axis differ by more than the equivalence margin, the top 30 groups differ by more groups than two random seeds differ by, and the tie-block rows of those images match the image of the tie-order key against the same y. Declaring the order (random, or a named secondary column) then removes or explains the effect.
- Tie: every paired group score difference between file order and random order stays inside the margin set from the development month's seed-to-seed spread, and the top 30 differ by no more groups than two random seeds do. Then the TLC file order carries no structure that leaks, and the default does not matter for this data.
- Failure: the reimplementation misses the baseline (for example the $0 tip block is not within the tolerance BASELINE_FIDELITY.md sets around 39 of 128 bins), or two random seeds disagree as much as file order and random order do, so the design cannot tell the readings apart. Such a result is reported as inconclusive, not as support.
