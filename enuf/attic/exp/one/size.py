# How many effects does one enuf.py explanation show? First fold only.
# Classify: effects of the winning class. Plan: cells that are changed.
# Last column: size of the strategy (for classify, the mean over classes).
# Usage: pypy3 size.py FILE   (task,file,rows,x,classes,median,min,max,strategy)
import sys,os,statistics as st; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T
L=open(sys.argv[1]).read().split("\n"); nk=0
if "folds4k" in sys.argv[1]:
  task,file,at=L[0],L[1],int(L[2])-1; _,tr,te=[l for l in L[3:] if l.strip()][0].split("\t")
else: task,file="plan",L[0]; _,tr,te=[l for l in L if l[:4]=="rnd\t"][0].split("\t")
tbl=T.read(file); tr,te=[[tbl.rows[int(i)-1] for i in s.split()] for s in (tr,te)]; te=te[:200]
if task=="plan":
  t=T.planner(tbl.names,tr); S=[sum(a!=b for a,b in zip(r,T.plan(t,r))) for r in te]; Z=len(T.strategy(T.Tbl(tbl.names,tr),lambda r:T.weighPlan(t,r)))
else:
  t=T.Tbl(tbl.names,tr)
  if task=="classify":
    ks={r[at] for r in tr}; nk=len(ks); P={k:T.Points(t,lambda r:r[at]==k) for k in ks}; S=[]
    for r in te:
      W={k:T.weighPoints(*P[k],r) for k in ks}; k=max(W,key=lambda k:T.total(*W[k],t.x)); S.append(len(T.top(W[k][1],t.x)))
    Z=T.mean(len(T.strategy(t,lambda r:T.weighPoints(*P[k],r))) for k in ks)
  else:
    y=(lambda r:r[at]) if at>=0 else (lambda r:T.disty(tbl,r)); m=T.Tree(t,y); S=[len(T.top(T.weighTree(m,r)[1],t.x)) for r in te]; Z=len(T.strategy(t,lambda r:T.weighTree(m,r)))
print(task,file.split("moot/")[1],len(tbl.rows),len(tbl.x),nk,st.median(S),min(S),max(S),Z,sep="\t")
