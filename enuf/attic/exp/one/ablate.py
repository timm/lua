# Ablate attic/enuf_full.py: score one split file with parts removed. It is
# not changed; parts are switched off from here.
# Usage: pypy3 ablate.py folds4k/FILE   (prints task,file,arm,value)
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf/attic"))
import data_full; sys.modules["data"]=data_full
import enuf_full as T; from stats import auc
Points,KEYS=T.Points,("few","doubt","leaf","cleaf","rounds"); OLD={k:getattr(T.the,k) for k in KEYS}
def flat(tbl,y):
  mu=T.mean(y(r) for r in tbl.rows); return lambda r:mu
ARMS=dict(full={},notree=dict(leaf=T.BIG,cleaf=T.BIG),nopoints=dict(points=flat),
          nodoubt=dict(few=1e-9,doubt=0),    # not 0: all-"?" columns make empty bins
          points50=dict(leaf=T.BIG,cleaf=T.BIG,rounds=50))
def switch(arm):
  T.Points=ARMS[arm].get("points",Points)
  for k in KEYS: setattr(T.the,k,ARMS[arm].get(k,OLD[k]))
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
for arm in ARMS:
  switch(arm); x=0
  for tr,te in folds:
    for r in tr: y(r)
    g=(T.classify if cls else T.regress)(T.Tbl(tbl.names,tr),y); got=[g(r) for r in te]
    if cls: x+=100*T.mean(auc([(s.get(k,0),y(r)==k) for s,r in zip(got,te)]) for k in {y(r) for r in te})
    else: mu=T.mean(map(y,tr)); x+=100*(1-sum(abs(a-y(r)) for a,r in zip(got,te))/(sum(abs(mu-y(r)) for r in te)+1e-32))
  say(arm,x/len(folds))
switch("full"); say("crowd",T.mean(crowd(tbl,tr) for tr,_ in folds)); say("rows",len(folds[0][0]))
