# Ablate enuf.py's planner: the plans of each variant, for mk.py to judge.
# Usage: pypy3 ablplan.py in/FILE.txt > out/FILE
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T
OLD=dict(vars(T.the)); ALL=10**9; snap=T.snap
ARMS=dict(full={}, noTop=dict(top=ALL), top5=dict(part=ALL), top1=dict(top=1,part=ALL),
          bins2=dict(bins=2), bins16=dict(bins=16), noSnap={})
L=open(sys.argv[1]).read().split("\n"); tbl=T.read(L[0]); pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]
for arm,new in ARMS.items():
  vars(T.the).update(OLD); vars(T.the).update(new)
  T.snap=(lambda tree,at,v:v) if arm=="noSnap" else snap
  for l in L[1:]:
    if l[:4]!="rnd\t": continue
    _,lb,td=l.split("\t"); t=T.planner(tbl.names,pick(lb))
    for r in pick(td): print(arm,*[repr(float(x)) if type(x) is float else x for x in T.plan(t,r)],sep="\t")
