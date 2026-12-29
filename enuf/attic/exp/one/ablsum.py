# Summarize abl.score: cost of removing each part of enuf.py, and whether
# that cost (or the gap to TabICL) tracks how crowded the rows are.
# Usage: ~/.venvs/tabicl/bin/python ablsum.py
import random,statistics as st
from lib4 import match,se,CLS,REG,rank
R={}
for l in open("abl.score"):
  t,f,k,v=l.rstrip().split("\t"); R.setdefault(t,{}).setdefault(f,{})[k]=float(v)
old={}
for l in open("new.score"): t,f,v=l.split("\t"); old[t,f]=float(v)
print("largest |full - new.score|",max(abs(R[t][f]["full"]-old[t,f]) for t,f in old))
def ranks(xs):
  o=sorted(xs); return [(o.index(x)+len(o)-1-o[::-1].index(x))/2 for x in xs]
def rho(a,b): return st.correlation(ranks(a),ranks(b))
def p(a,b,n=5000):
  random.seed(1); a,b=ranks(a),ranks(b); r=abs(st.correlation(a,b)); b=b[:]; hit=0
  for _ in range(n): random.shuffle(b); hit+=abs(st.correlation(a,b))>=r
  return (hit+1)/(n+1)
def partial(a,b,c):
  x,y,z=rho(a,b),rho(a,c),rho(b,c); return (x-y*z)/((1-y*y)*(1-z*z))**.5
A=["notree","nopoints","nodoubt","points50"]
for t,T in(("regress",REG),("classify",CLS)):
  icl=dict(zip(T["sets"],T["V"]["TabICL"])); D={}
  for f in T["sets"]: D[f]={**R[t][match(f,R[t])],"icl":icl[f]}
  for s,F in(("SE",[f for f in D if se(f)]),("non-SE",[f for f in D if not se(f)]),("all",list(D))):
    rk=rank({k:[-D[f][k] for f in F] for k in["full"]+A}); print(f"\n{t} {s} n={len(F)} full {st.mean(D[f]['full'] for f in F):.1f} rank {rk['full']}")
    for k in A:
      d=[D[f]["full"]-D[f][k] for f in F]
      print(f"  {k:9} {st.mean(D[f][k] for f in F):5.1f} rank {rk[k]} cost {st.mean(d):+.1f} +-{st.stdev(d)/len(d)**.5:.1f} median {st.median(d):+.1f} full wins/ties/loses {sum(x>1 for x in d)}/{sum(abs(x)<=1 for x in d)}/{sum(x<-1 for x in d)}")
  F=list(D); c=[D[f]["crowd"] for f in F]; n=[D[f]["rows"] for f in F]
  print(f"\n{t}: crowd median {st.median(c):.2f}; rho(crowd,rows) {rho(c,n):+.2f}. Bingo predicts rho > 0 below")
  for k in["icl"]+A:
    v=[D[f]["icl"]-D[f]["full"] if k=="icl" else D[f]["full"]-D[f][k] for f in F]
    print(f"  {'gap to TabICL' if k=='icl' else 'cost of '+k:18} rho {rho(c,v):+.2f} p {p(c,v):.3f} | holding rows fixed {partial(c,v,n):+.2f}")
