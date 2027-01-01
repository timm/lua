# To do

## Redo all optimization results with more rows in the judge (N=1024, not 128)

Each changed row is scored by its nearest neighbor among N random test rows
(`--near` in `enuf_rq.py`, now 128). Larger N judges better, and changes the scores.

Design data only (`tables/near.py`, run with more values of N). "win" = ENUF's mean win.
"right" = how often the judge picks the better of two real rows (median).

| N    | win, 22 tables | right | win, 9 largest | right | secs/100 rows |
|-----:|---------------:|------:|---------------:|------:|--------------:|
|   32 | 46 | 68% | 42 | 68% | 0.01 |
|   64 | 49 | 71% | 47 | 72% | 0.01 |
|  128 | 55 | 74% | 50 | 73% | 0.02 |
|  256 | 57 | 77% | 52 | 79% | 0.03 |
|  512 | 61 | 81% | 54 | 80% | 0.05 |
| 1024 | 66 | 84% | 56 | 86% | 0.10 |
| 2048 | -- | --  | 56 | 91% | 0.19 |

Is there a knee? Not a sharp one. On the 9 largest tables, win levels off around
512 to 1024. On all 22, it is still rising at 1024. So use N=1024 or, for smaller
tables, all the other test rows (only 23 of the 60 design tables have 1024).
`improve` already does that: `min(the.near, len(test) - 1)`.

- [ ] ENUF, LightGBM, TabICL: design (`tables/rerun.py`), then holdout, once
- [ ] XTREE, SA, NSGA-III, Random: design (`tables/others.py`)
- [ ] ablation, optimization columns (`--rq5`, `tables/extra.py`, `tables/mkab.py`)
- [ ] less-than-ENUF (`tables/less.py`)
- [ ] CFRL: slow (9 to 59 minutes per table). Its old rig also differs (45 rows). Ask first.
- [ ] Time them again: a larger N must not count as learner time
- [ ] Paper: N=128 in Sections 4.2.2 and 4.4; tables of older optimizers, CFRL, ablation;
      the RQ4, RQ5, RQ6 text; abstract and introduction
- [ ] Paper: say that N was changed after the first holdout run, and why (design data only)

N was picked using design data. ENUF itself stays frozen: no tuning on the holdout data.
