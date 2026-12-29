# Can planning be "distinguish, sort, apply"? For each column: effect = gap
# to the best leaf's middle * pull. Sort, keep some, set those. No walk.
# Usage: pypy3 pipe.py in/FILE.txt   (arm, new row)
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf/attic")); import enuf_cut as T
def effects(tree,row):
  best=tree
  while best.bin: best=min(best.no,best.yes,key=lambda t:t.here.mu)
  E=[]
  for at in tree.pull:
    if best.cols[at].n:
      v=best.cols[at].mid(); E.append((T.gap(tree.cols[at],row[at],v)*tree.pull[at],at,v))
  return sorted(E,key=lambda e:-e[0])
def sortplan(tree,row,eps=0,top=None):
  E=effects(tree,row); new=row[:]
  for e,at,v in E[:top]:
    if e>eps*E[0][0]: new[at]=v
  return new
up=lambda v:int(-(-v//1))
L=open(sys.argv[1]).read().split("\n"); tbl=T.read(L[0]); X=len(tbl.x); pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]
for l in L[1:]:
  if l[:4]!="rnd\t": continue
  _,lb,td=l.split("\t"); t=T.planner(tbl.names,pick(lb))
  for r in pick(td):
    for a,p in dict(now=T.plan(t,r),sort10=sortplan(t,r,.1),sort20=sortplan(t,r,.2),top3=sortplan(t,r,0,3),top5=sortplan(t,r,0,5),top5_20=sortplan(t,r,.2,5),top7=sortplan(t,r,0,7),top10=sortplan(t,r,0,10),all=sortplan(t,r),sqrt=sortplan(t,r,0,up(X**.5)),x4=sortplan(t,r,0,max(5,up(X/4))),x3=sortplan(t,r,0,max(5,up(X/3)))).items():
      print(a,*[repr(float(x)) if type(x) is float else x for x in p],sep="\t")
