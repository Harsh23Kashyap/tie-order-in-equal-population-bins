# src/tiebin

A numpy reimplementation of the parts of DIVAN (arXiv 2503.08463v1) this study needs. No DIVAN code was released.

- `binning.py`: equal-population bins by sort position (Section 3.1), the Section 3.2 histogram pseudocode, and the tie orders under study (file order, numpy default, seeded random with one stream per column, and ordering by a key column).
- `images.py`: count aggregates over three binned dimensions, 12 images per aggregate (each dimension as z, in 4 partitions of 32 bins), the Section 5 pixel rule, the mean-red image score and summed group scores (Section 6).
- `analysis.py`: the analysis plan in PROTOCOL.md, with top-30 differences, the Monte Carlo rank test against 19 seeds, the tie margin and the month and overall verdicts.
- `data.py`: loads the 16 study columns of a TLC yellow parquet file and drops rows with a null in any of them.

Scripts add `src/` to the import path themselves. Tests: `environment/.venv/bin/python -m pytest -q tests`.
