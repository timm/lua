# cold.py : time ENUF on one table, in a fresh process (so PyPy starts cold)
# usage, from this folder: while read t k f; do pypy3 -B cold.py $t $k $f </dev/null; done < cold_pick.txt
# prints: task, file, secs for the first fold, mean of 10 folds, 10th fold
import os
import sys,time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
W=sys.argv[1:]; sys.argv=["x"]
from enuf_rq import *
task,kind,file=W
import random
j=o(set="design",task=task,kind=kind,file=file)
random.seed(1); g=score.__globals__
tbl,y=load(j); how=improve if task=="optimize" else predict
it=how(j,tbl,y,ENUF[task]); a=[r[1] for r in it]
print(task,file,a[0],sum(a)/len(a),a[-1],sep="\t")
