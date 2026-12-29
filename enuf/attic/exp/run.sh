# Rescore enuf.py on all data. Needs ~/gits/moot, ~/gh/enuf-dev (branch
# 26dec28), pypy3, and a python3 with numpy + matplotlib, named in $PY.
# Usage: PY=~/.venvs/plot/bin/python sh run.sh
cd "$(dirname "$0")" || exit 1; PY=${PY:-python3}
cd plan; mkdir -p in out
[ -n "$(ls in)" ] || $PY mk.py mk                    # make the splits
ls in/*.txt | xargs -P4 -I{} sh -c 'pypy3 runp.py {} > out/$(basename {} .txt)'
$PY mk.py judge > new.json                           # 1NN over 128 rows
cd ../one; mkdir -p folds4k new
[ -n "$(ls folds4k)" ] || pypy3 folds4k.py           # make the splits
xargs -P7 -I{} sh -c 'pypy3 runn.py score "folds4k/{}" > "new/{}"' < todo.txt
cat new/*@* > new.score
