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
