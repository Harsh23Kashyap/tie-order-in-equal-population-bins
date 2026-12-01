# tests

Unit tests for `src/tiebin` on small synthetic arrays: tie orders, the ceil rule, histogram binning, cross-column independence of random ties, the pixel rule and the 12 images per aggregate. `test_extension.py` covers the sealed runners: the rank test, effect, tie and inconclusive verdicts, the all-three-months rule, every arm's ordering, refusal without a matching seal, write-once outputs, the evaluation input pin, and a download that fails or lacks a column being pinned as failed with no substitute month. Run from the package root:

```
environment/.venv/bin/python -m pytest -q tests
```
