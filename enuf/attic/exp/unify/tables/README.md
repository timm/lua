Scripts and results behind some tables of the paper. DESIGN data only.

| paper | script | results |
|---|---|---|
| Table 12 (other optimizers) | others.py (env: WHO, NJ) | {XTREE,SA,NSGA3,Random}_50.tsv; Alves_50.tsv was run, then dropped from the paper |
| Fig. 5, Table 13 (less-than-ENUF) | less.py | rq2less.tsv |
| Table 13 (ablation) | extra.py (extra constants), mkab.py (prints the rows; the paper rounds these to whole points, and omits its "no snapping" row) | rq5_new.tsv, rq5x.tsv |
| rival scores (optimization) | rerun.py (env: WHO, DATA, NJ) | rerun_{TabICL,LightGBM}_design.tsv; do not use its times (many tables at once) |
| Table 11 (RQ3, speeds) | ENUF: ../enuf_rq.py --rq2, under PyPy, one long job, one table at a time. Others: solo.py (env: WHO), under CPython | ENUF: ../results/rq2.tsv; solo_{TabICL,LightGBM}.tsv; TabICL regression, classification: ../etc/rivals.tsv |
| (not in paper) ENUF's times under CPython | ../enuf_rq.py --rq2 | time_enuf.tsv |
| (not in paper) PyPy is slower than CPython for single, cold runs | cold.py, fresh process per table | cold_pick.txt (60 random design tables), cold_{python3.13,pypy3}.tsv |

Columns: set, task, SE or not, file, learner, mean score, secs per fold, mean number of changes.

others.py also needs the older optimizers in ~/gh/balsa-dev/notbad (not in this repo).
NSGA3 needs pymoo. CFRL (reinforcement learning) was run, then dropped from the paper; its results are in ~/gh/balsa-dev/runs/sweep/rl3k.txt.

Details omitted from the paper:
- Table 10: for each data set, take the median number of columns used to explain one row (over up to 200 test rows). The table shows the mean and standard deviation of those medians.
- Table 11: times are for one train and one test. They exclude loading the data, but include converting it to each learner's format.
- PyPy: Table 11's ENUF times need a warm PyPy. Run once from a cold start, PyPy was slower than CPython on 58 of 60 data sets.
- Snapping: when ENUF suggests a change, it picks a value seen in the data. Without that, scores hardly change, but ENUF can suggest values that no one can use.
