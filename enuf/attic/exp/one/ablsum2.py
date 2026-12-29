# Summarize the ablation of enuf.py on the paper's Table 1 problems.
# Reads abl2.score (ablate2.py) and ../plan/abl2.json (ablplan.py, judged).
# Usage: ~/.venvs/tabicl/bin/python ablsum2.py
import json,random,statistics as st
from lib4 import CLS,REG,rank,match
R={}
for l in open("abl2.score"):
  t,f,k,v=l.rstrip().split("\t"); R.setdefault(t,{}).setdefault(f,{})[k]=float(v)
SE="config systems process binary_config".split()
R["optimize"]={}
import glob,os
D={os.path.basename(f):f.split("/")[-2] for f in glob.glob(os.path.expanduser("~/gits/moot/optimize/*/*.csv"))}
for l in open("../plan/abl2.json"): r=json.loads(l); R["optimize"]["optimize/%s/%s"%(D[r["file"]],r["file"])]=r
isse=lambda f:"/se/" in f or (f.startswith("optimize/") and f.split("/")[1] in SE)
def sign(w,l):
  from math import comb
  n=w+l; k=min(w,l); return min(1,2*sum(comb(n,i) for i in range(k+1))/2**n) if n else 1
for t in("classify","regress","optimize"):
  A=[k for k in next(iter(R[t].values())) if k not in("full","crowd","rows","file") and not k.endswith("_chg")]
  for s,F in(("SE",[f for f in R[t] if isse(f)]),("non-SE",[f for f in R[t] if not isse(f)])):
    rk=rank({k:[-R[t][f][k] for f in F] for k in["full"]+A}); m=lambda k:st.mean(R[t][f][k] for f in F)
    print(f"\n{t} {s} n={len(F)}   full {m('full'):.1f} rank {rk['full']}"+(f" changes {m('full_chg'):.1f}" if t=="optimize" else ""))
    for k in A:
      d=[R[t][f][k]-R[t][f]["full"] for f in F]; w,l=sum(x>1 for x in d),sum(x<-1 for x in d)
      print(f"  {k:8} {m(k):5.1f} rank {rk[k]}  vs full {st.mean(d):+5.1f} median {st.median(d):+5.1f}  better/tie/worse {w}/{len(F)-w-l}/{l}  p {sign(w,l):.3f}"+(f" changes {m(k+'_chg'):.1f}" if t=="optimize" else ""))
def ranks(xs):
  o=sorted(xs); return [(o.index(x)+len(o)-1-o[::-1].index(x))/2 for x in xs]
def rho(a,b): return st.correlation(ranks(a),ranks(b))
def part(a,b,c): x,y,z=rho(a,b),rho(a,c),rho(b,c); return (x-y*z)/((1-y*y)*(1-z*z))**.5
def pperm(a,b,c,n=4000):
  random.seed(1); r=abs(part(a,b,c)); b=b[:]; h=0
  for _ in range(n): random.shuffle(b); h+=abs(part(a,b,c))>=r
  return (h+1)/(n+1)
print("\nBingo: is the gap to rivals bigger when rows are less crowded? (rho>0 = yes)")
for t,T in(("regress",REG),("classify",CLS)):
  for who in("TabICL","LightGBM"):
    V=dict(zip(T["sets"],T["V"][who])); P=[]
    for f in V:
      try: g=match(f,R[t])
      except AssertionError: continue
      P.append((R[t][g]["crowd"],V[f]-R[t][g]["full"],R[t][g]["rows"]))
    c,g,n=map(list,zip(*P)); print(f"  {t} {who} n={len(P)} rho {rho(c,g):+.2f}; rows held fixed {part(c,g,n):+.2f} p {pperm(c,g,n):.3f}; median crowd {st.median(c):.2f}")
