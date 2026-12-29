# Ablate the current enuf.py: score one split file with parts changed. It is
# not edited; parts are switched from here. Also, how crowded are the rows?
# Usage: pypy3 ablate2.py folds4k/FILE   (prints task,file,arm,value)
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T; from enuf_eg import auc
OLD=dict(vars(T.the)); ALL=10**9
def points(tbl,y):              # regress, but with points
  p=T.Points(tbl,y); return lambda r:T.total(*T.weighPoints(*p,r),tbl.x)
def trees(tbl,y):               # classify, but with one tree per class
  t={k:T.Tree(tbl,lambda r:y(r)==k) for k in {y(r) for r in tbl.rows}}
  return lambda r:{k:T.total(*T.weighTree(t[k],r),tbl.x) for k in t}
ARMS=dict(full={}, swap={}, noTop=dict(top=ALL), top5=dict(part=ALL), top1=dict(top=1,part=ALL),
          bins2=dict(bins=2), bins16=dict(bins=16), noDoubt=dict(few=1e-9,doubt=0))
def crowd(tbl,rows,d=4,b=5):
  "cells used / cells usable, after the paper's projection; small = Bingo"
  t=T.Tbl(tbl.names,rows[:1000]); R=t.rows
  D=lambda p,q:(sum(T.gap(t.cols[a],p[a],q[a])**2 for a in t.x)/len(t.x))**.5
  P=[R[0]]
  while len(P)<=d: P.append(max(R,key=lambda r:D(r,P[-1])))
  cell=[()]*len(R)
  for p,q in zip(P,P[1:]):
    w=D(p,q)+1e-32; X=[(D(r,p)**2+w*w-D(r,q)**2)/(2*w) for r in R]; lo,hi=min(X),max(X)
    cell=[c+(min(b-1,int(b*(x-lo)/(hi-lo+1e-32))),) for c,x in zip(cell,X)]
  return len(set(cell))/min(len(R),b**d)
L=open(sys.argv[1]).read().split("\n"); task,file,at=L[0],L[1],int(L[2])-1
tbl=T.read(file); cls=task=="classify"; memo={}
pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]
def dy(r):
  if id(r) not in memo: memo[id(r)]=T.disty(tbl,r)
  return memo[id(r)]
y=(lambda r:r[at]) if cls or at>=0 else dy
folds=[tuple(map(pick,l.split("\t")[1:])) for l in L[3:] if l.strip()]
say=lambda k,v:print(task,file.split("moot/")[1],k,"%.4f"%v,sep="\t")
for arm,new in ARMS.items():
  vars(T.the).update(OLD); vars(T.the).update(new); x=0
  f=(trees if cls else points) if arm=="swap" else (T.classify if cls else T.regress)
  for tr,te in folds:
    for r in tr: y(r)
    g=f(T.Tbl(tbl.names,tr),y); got=[g(r) for r in te]
    if cls: x+=100*T.mean(auc([(s.get(k,0),y(r)==k) for s,r in zip(got,te)]) for k in {y(r) for r in te})
    else: mu=T.mean(map(y,tr)); x+=100*(1-sum(abs(a-y(r)) for a,r in zip(got,te))/(sum(abs(mu-y(r)) for r in te)+1e-32))
  say(arm,x/len(folds))
vars(T.the).update(OLD); say("crowd",T.mean(crowd(tbl,tr) for tr,_ in folds)); say("rows",len(folds[0][0]))
