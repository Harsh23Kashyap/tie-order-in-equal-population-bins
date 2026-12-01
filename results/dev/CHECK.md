# Discriminating-power check (development month only)

Written on 30 Nov 2026 before `scripts/run_dev_power.py` ran. The outcome is appended below the criteria after the run.

The question: at one month of TLC yellow rows, can the design reproduce the paper's qualitative ordering and tell a real tie-order effect from seed noise?

Arms scored on January 2019, 16 dimensions, 560 aggregates, 6,720 images, 120 groups:

- seed 1 and seed 2: ties in a seeded random order (the controls).
- pickup: ties ordered by pickup time, the order the paper chose on purpose for Figure 7(c). A positive control, because pickup time is known to carry structure.
- null: the seed 1 bins with each dimension's bin array shuffled on its own, which removes every dependence between dimensions.

Not scored on this month: file order and numpy default order. They carry the hypothesis and are first scored on the evaluation month after the seal.

Criteria, fixed before the run:

- P1, the paper's top against bottom ordering (Figure 11): at least 30 of the 120 seed 1 groups score above the highest null group score, so the top 30 groups are all separable from independence.
- P2, negative control: seeds 1 and 2 differ by at most 2 of the top 30 groups.
- P3, positive control: pickup-time ties move at least one group with a heavy-tie axis (one value on at least half the rows) by more than 3 times the largest seed-to-seed change of any group.
- P4, reported and not gated: how many of the top 30 groups differ between pickup-time ties and each seed. This is the primary endpoint's response to a known effect.

The design discriminates if P1, P2 and P3 all hold. If P2 fails, seeds disagree too much for the endpoint to mean anything at this scale. If P3 fails, a known tie-order effect is invisible to the score and the endpoint has no power.

## Outcome of run-001 (first attempt, kept as run)

`results/dev/run-001/`, exit 0, 119.5 s in its receipt, `power.json` sha256 `1e5f23a7f8c54b41fa2bb94be9bc5858612fc7fc0d8487d14102c31f4669d39b`. Label: actual local execution, development month only.

The numbers met all three criteria: 98 of 120 seed 1 groups scored above the highest null group score (2.067), seeds 1 and 2 differed by 0 of the top 30 groups (largest group score change 0.0093), and pickup-time ties moved 91 of the 92 heavy-tie groups by more than 3 times that. Pickup-time ties changed 11 of the top 30 groups against either seed. The null's mean image score was 0.0368.

The run is still not a valid check, because it exposed a flaw in the random arm. `order_random` drew one permutation per seed and reused it for every column, so the rows tied in one column and the rows tied in another were placed in the same random order. For two near-constant columns that lines up their tie blocks, and the pair looks like a near one-to-one pair, which the score ranks low (GAP.md, weakness 4). 22 of 120 seed 1 groups scored below the null's highest group score, and the bottom five were all pairs of heavy-tie columns, for example MTA tax with improvement surcharge at 0.74 against null group scores of 2.05 to 2.07. This cause is read from the code, not measured. run-002 tests it: with the fix, those pairs should score near the null. The fix gives each column its own random stream, `default_rng([seed, column])`, and a unit test checks that two tie-only columns no longer share bins. The criteria above stay as written. run-002 repeats the check with the fix.

## run-002, first two attempts (did not start)

The corrected check did not start inside the stage's time box. It waited in the heavy queue behind another package's timing job and was stopped before it began, so no `run-002` directory exists. Until it runs, the design's power is shown only by run-001, whose random arm had the flaw above. The protocol must not be sealed before run-002 meets P1, P2 and P3. Exact command, from `toolkit/`:

```
python3 -m prt heavy -- /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' /usr/bin/env -i HOME=/tmp PATH=/usr/bin:/bin <pkg>/environment/.venv/bin/python <pkg>/scripts/with_receipt.py <pkg>/results/dev/receipts/run-002.json.gz --input <root>/cache/tlc/yellow_tripdata_2019-01.parquet -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_dev_power.py --out <pkg>/results/dev/run-002
```

run-001 took 119.5 s of compute, so run-002 should need about 2 minutes once it holds the lock (an estimate from run-001, not a measurement of run-002).

Second attempt, 1 Dec 2026 (stage 8): queued at 00:02:26 IST with the command above and stopped at 00:15:38 IST, still waiting for the heavy lock behind another package's timing job. It never started, so run-002 is still unrun and the protocol is not sealed. Log: `results/dev/queue-run-002.log`.

Third attempt, 1 Dec 2026 (stage 8, resumed): queued at 00:18:54 IST with the same command, waited about 63 minutes behind other packages' jobs, started at about 01:22 and exited 0 at 01:24:01 IST. Log: `results/dev/queue-run-002-attempt3.log`.

## Outcome of run-002

`results/dev/run-002/`, exit 0, 120.9 s in its receipt (`results/dev/receipts/run-002.json.gz`, sha256 `eb04fcd09e5304565b92e78e84117e97e464340f81d5beaf083628035d826297`), `power.json` sha256 `1c293139b7c405de9ffe75f43a9397edbf16a6368cfe3c54cb226563265bcd06`. Label: actual local execution, development month only.

All three criteria held, so the design discriminates and the protocol may be sealed:

- P1: 119 of 120 seed 1 groups scored above the highest null group score (2.067). The criterion was at least 30.
- P2: seeds 1 and 2 differed by 0 of the top 30 groups, and the largest group score change between them was 0.0099. The criterion was at most 2.
- P3: pickup-time ties moved 91 of the 92 heavy-tie groups by more than 3 times 0.0099. The criterion was at least 1.
- P4, reported only: pickup-time ties changed 16 of the top 30 groups against each seed (11 in run-001).

The fix behaved as predicted. The five lowest groups of run-001, all pairs of heavy-tie columns at 0.73 to 0.93, scored 2.08 to 2.67 in run-002, against null group scores of 2.053 to 2.067. The one seed 1 group still below the null maximum is pickup with dropoff time (0.93 in both runs), which has no heavy-tie column. The null's mean image score was 0.0368.

Seed 1's top 30 groups differ in 17 places between run-001 (one permutation for every column) and run-002 (one stream per column). The two seeds inside each run differ in 0, so those 17 come from sharing one order across columns. This is why `PROTOCOL.md` tests the file arm, which also uses one order for every column, against random orders shared by every column.
