# How many attributes are enough? Fixed k against k that grows with |x|.
# Usage: ~/.venvs/tabicl/bin/python ksum.py
import statistics as st,os,json,sys
from lib4 import se,CLS,REG
R={}
for l in open("whyk.score"): t,f,k,v=l.split("\t"); R.setdefault(t,{}).setdefault(f,{})[k]=float(v)
isse=lambda f:"/se/" in f or se(os.path.basename(f))
rows={}
for l in open("todo.txt"):
  L=open("folds4k/"+l.strip()).read().split("\n"); rows[L[1].split("moot/")[1]]=len(L[3].split("\t")[1].split())
def table(t,D,ks,full,row):
  print("\n"+t,"mean score by k"); 
  G=[("SE",lambda f:isse(f)),("non-SE",lambda f:not isse(f)),("x<=10",lambda f:D[f]["x"]<=10),("x 11-20",lambda f:10<D[f]["x"]<=20),("x 21-30",lambda f:20<D[f]["x"]<=30),("x>30",lambda f:D[f]["x"]>30)]
  if row: G+=[("train<500",lambda f:rows[f]<500),("train>=1000",lambda f:rows[f]>=1000)]
  for n,ok in G+[("all",lambda f:True)]:
    F=[f for f in D if ok(f)]
    if F: print(f"  {n:12} n={len(F):3}",{k.replace("top",""):round(st.mean(D[f][k] for f in F),1) for k in ks})
  F=list(D); X=[D[f]["x"] for f in F]; d=[D[f][full]-D[f][ks[1]] for f in F]; r=lambda v:[sorted(v).index(z) for z in v]
  print("  rho(|x|, loss at k=5) %+.2f"%st.correlation(r(X),r(d)),*(["rho(rows, loss at k=5) %+.2f"%st.correlation(r([rows[f] for f in F]),r(d))] if row else []))
ks=["top3","top5","top7","top10","topSqrt","top4th5","top3rd5","topAll"]
for t in("regress","classify"): table(t,R[t],ks,"topAll",True)
os.chdir("../plan"); sys.path.insert(0,"."); from tab import X
P={r["file"]:{**r,"x":X[r["file"]]} for r in map(json.loads,open("pipe.json"))}
table("plan",P,["top3","top5","top7","top10","sqrt","x4","x3","all","now"],"now",False)
for n,F in(("SE",[f for f in P if se(f)]),("non-SE",[f for f in P if not se(f)])): print("  changes",n,{k:(round(st.mean(P[f][k+"_chg"] for f in F),1),round(max(P[f][k+"_chg"] for f in F))) for k in("top5","top7","top10","sqrt","x4","x3","all","now")})
