# Written before running the new ENUF on the holdout data (2026-12-31)

The code is frozen as of the commit that adds this file. The holdout is run once
(`enuf_rq.py --rq6`) and whatever comes out is reported.

The same holdout tables were used once before, to certify the earlier ENUF
(~/gh/enuf/results/rq6.tsv). So this is the second ENUF tested on them. No holdout
score was used while designing this version.

Claims, for each of six groups (3 tasks x SE, non-SE):

1. ENUF is in the top statistical rank (versus TabICL and LightGBM).
2. ENUF's mean score is no more than 3 points below the earlier ENUF's.
3. On SE optimization, less-than-ENUF (at most three changes) loses no more than
   5 points of mean win, compared to ENUF.

# Results (added after the run; nothing above, and no code, was changed)

1. Held: ENUF is rank 1 in all six groups.
2. Held: versus the earlier ENUF, mean changes are +0.1, +0.1 (classify SE, non-SE),
   -2.6, +0.2 (regress), +3.5, -0.5 (optimize).
3. FAILED: on SE optimization, less-than-ENUF loses 10.7 points (31.3 versus 42.1)
   and falls to rank 2.
