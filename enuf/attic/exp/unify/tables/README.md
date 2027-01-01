Scripts and results behind some tables of the paper. DESIGN data only.

| paper | script | results |
|---|---|---|
| Table 10 (other optimizers) | others.py (env: WHO, NJ) | {XTREE,SA,NSGA3,Random}_50.tsv; Alves_50.tsv was run, then dropped from the paper |
| Table 12, 13 (less-than-ENUF) | less.py | rq2less.tsv |
| Table 13 (ablation) | extra.py (extra constants), mkab.py (prints the rows) | rq5_new.tsv, rq5x.tsv |
| rival scores (optimization) | rerun.py (env: WHO, DATA, NJ) | rerun_{TabICL,LightGBM}_design.tsv; do not use its times (many tables at once) |
| Table 11 (RQ3, speeds) | solo.py (env: WHO), one table at a time | solo_{TabICL,LightGBM}.tsv, time_enuf.tsv; TabICL regression, classification: ../etc/rivals.tsv |
| Section 5.3 (PyPy does not help single runs) | cold.py, fresh process per table | cold_pick.txt (60 random design tables), cold_{python3.13,pypy3}.tsv |

Columns: set, task, SE or not, file, learner, mean score, secs per fold, mean number of changes.

others.py also needs the older optimizers in ~/gh/balsa-dev/notbad (not in this repo).
NSGA3 needs pymoo. Table 11's CFRL results are from ~/gh/balsa-dev/runs/sweep/rl3k.txt.
