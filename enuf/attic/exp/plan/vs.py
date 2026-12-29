from tab import *
from all import rank
raw=[json.loads(l) for l in open(os.path.expanduser("~/gh/enuf-dev/etc/exp/out4k/opt.out")) if l[0]=="{"]; print([k for k in raw[0]])
O={r["file"]:r for r in raw}; K=["TabICL","LightGBM","rules","SA","NSGA3","XTREE","DiCE","revise"]; K=[k for k in K if all(k in O[f] for f in fs)]; print("complete arms",K)
V={k:{f:O[f][k] for f in fs} for k in K}; V["tree.py"]={f:PY[f]["py"] for f in fs}
C={k:{f:O[f].get(k+"_chg") for f in fs} for k in K}; C["tree.py"]={f:PY[f]["py_chg"] for f in fs}
S={k:st.mean(O[f][k+"_secs"] for f in fs) for k in K}
rk={n:rank({k:[-v[f] for f in F] for k,v in V.items()}) for n,F in(("SE",[f for f in fs if se(f)]),("non",[f for f in fs if not se(f)]),("all",fs))}
for k in sorted(V,key=lambda k:-st.mean(V[k].values())):
  m=lambda F:"%.0f"%st.mean(V[k][f] for f in F); d=[V["tree.py"][f]-V[k][f] for f in fs]; c=[C[k][f] for f in fs]
  print(f"{k:9} SE {m([f for f in fs if se(f)])} non {m([f for f in fs if not se(f)])} all {m(fs)} ranks {[rk[n][k] for n in rk]} len {st.mean(c) if None not in c else -1:.1f} per {st.mean(100*x/X[f] for x,f in zip(c,fs)) if None not in c else -1:.0f}% secs {S.get(k,-1):.2f} | tree-minus {st.mean(d):+.1f}+-{st.stdev(d)/60**.5:.1f} {sum(x>1 for x in d)}/{sum(abs(x)<=1 for x in d)}/{sum(x<-1 for x in d)}")
c=[r for r in raw if "cfrl@1000" in r]; print("cfrl",len(c),st.mean(r["cfrl@1000"] for r in c),"tree on same",st.mean(PY[r["file"]]["py"] for r in c),st.mean(r["cfrl@1000_secs"] for r in c))
