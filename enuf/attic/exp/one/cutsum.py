# Do the cuts to enuf.py hold? cut.score vs new.score (before) vs TabICL.
# Usage: ~/.venvs/tabicl/bin/python cutsum.py
import random,statistics as st
from math import comb
from lib4 import match,se,CLS,REG
def load(f):
  R={}
  for l in open(f): t,k,v=l.split("\t"); R.setdefault(t,{})[k]=float(v)
  return R
new,old=load("cut.score"),load("new.score"); random.seed(1)
abl={}
for l in open("abl.score"): t,f,k,v=l.split("\t"); abl[t,f,k]=float(v)
print("largest gap to the ablation's arms",max(abs(new[t][f]-abl[t,f,{"regress":"nopoints","classify":"notree"}[t]]) for t in new for f in new[t]))
for t,T in(("regress",REG),("classify",CLS)):
  icl=dict(zip(T["sets"],T["V"]["TabICL"])); lg=dict(zip(T["sets"],T["V"]["LightGBM"])); k={f:match(f,new[t]) for f in icl}
  for s,F in(("SE",[f for f in icl if se(f)]),("non-SE",[f for f in icl if not se(f)]),("all",list(icl))):
    d=[old[t][k[f]]-new[t][k[f]] for f in F]; w,l=sum(x>1 for x in d),sum(x<-1 for x in d); n=w+l
    p=min(1,2*sum(comb(n,i) for i in range(max(w,l),n+1))/2**n)
    print(f"{t:8} {s:6} n={len(F)} before {st.mean(old[t][k[f]] for f in F):.1f} after {st.mean(new[t][k[f]] for f in F):.1f} TabICL {st.mean(icl[f] for f in F):.1f} LightGBM {st.mean(lg[f] for f in F):.1f} | loss {st.mean(d):+.2f}, worse/same/better {w}/{len(d)-n}/{l} sign p {p:.3f}")
  F=list(icl); D={f:old[t][k[f]]-new[t][k[f]] for f in F}; ok=both=0
  for _ in range(2000):
    random.shuffle(F); A,B=F[::2],F[1::2]
    if st.mean(D[f] for f in A)<=1: ok+=1; both+=st.mean(D[f] for f in B)<=1
  print(f"  2000 random halves: loss <= 1 on one half {ok}; of those, also <= 1 on the other {both}")
