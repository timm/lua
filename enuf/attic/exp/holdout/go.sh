# The holdout run, once; then the rivals on Table 1's planning problems and
# its 12 system regressions. Usage: bash go.sh
cd "$(dirname "$0")"; V=~/.venvs/tabicl/bin/python
all(){ $V run.py $1 split; pypy3 run.py $1 enuf; $V run.py $1 lgbm; $V run.py $1 tabicl; $V run.py $1 judge; }
all list > run_list.log 2>&1
TSV=table1.tsv all table1 > run_table1.log 2>&1
