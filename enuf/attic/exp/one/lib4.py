import json,os,sys,statistics as st
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev/etc/exp"))
from all import se,CLS,REG,rank
def match(k,D):
  c=[p for p in D if p==k or p.endswith("/"+k)]; assert len(c)==1,(k,c); return c[0]
def loadg(fn):
  G={}
  for l in open(fn):
    w=l.rstrip().split("\t"); G.setdefault(w[0],{}).setdefault(tuple(w[3:7]),{})[w[1]]=(float(w[7]),float(w[8]))
  return G
def d(a,b):
  x=[p-q for p,q in zip(a,b)]; return "%+5.1f +- %.1f W/T/L %d/%d/%d"%(st.mean(x),st.stdev(x)/len(x)**.5,sum(v>1 for v in x),sum(abs(v)<=1 for v in x),sum(v<-1 for v in x))
def report(G,task,t,top=6,show=True):
  "pick a config on one half of the sets, score it on the other; swap"
  S=sorted(t["sets"]); V={k:dict(zip(t["sets"],v)) for k,v in t["V"].items()}
  X={c:{f:v[match(f,v)][0] for f in S} for c,v in G[task].items()}
  A,B=S[::2],S[1::2]; m=lambda c,F:st.mean(X[c][f] for f in F); cv={}
  for tr,te in((A,B),(B,A)):
    c=max(X,key=lambda c:m(c,tr)); print("  picked",c,"train half %.1f test half %.1f"%(m(c,tr),m(c,te)))
    for f in te: cv[f]=X[c][f]
  if show:
    for c in sorted(X,key=lambda c:-m(c,S))[:top]: print("   ",c,"%.1f"%m(c,S),"leaves %.0f"%st.mean(v[1] for v in G[task][c].values()))
  V["NEW cv"]=cv
  for n,F in(("SE",[f for f in S if se(f)]),("nonSE",[f for f in S if not se(f)]),("all",S)):
    g=lambda k:[V[k][f] for f in F]
    print("  ",n,len(F),{k:round(st.mean(g(k)),1) for k in V},"\n      rank",rank({k:[-x for x in g(k)] for k in V}),"\n      new-rules",d(g("NEW cv"),g("enuf rules")),"| new-LGBM",d(g("NEW cv"),g("LightGBM")),"| new-TabICL",d(g("NEW cv"),g("TabICL")))
  return X
