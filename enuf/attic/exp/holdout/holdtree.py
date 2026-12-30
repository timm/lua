# Make ../charts/holdtree.pdf: like tree.pdf, but for the 104 holdout problems.
# y.py's scores: run_y.log. Rivals: run_list.log, then run_list2.log (which
# overrides it; see NOTES). Usage: ~/.venvs/tabicl/bin/python holdtree.py
import json,sys,os,statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,"../../..")
from enuf_eg import rank
import matplotlib,matplotlib.ticker; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":9})
C={"TabICL":("#111111",1.2),"LightGBM":("#2563a8",1.1),"ENUF":("#c22f2f",2),"ENUF5":("#c22f2f",2),"ENUF2":("#d98200",1.4)}
N={"tabicl":"TabICL","lgbm":"LightGBM","y":"y.py"}
D={}; OLD={}   # OLD = the frozen enuf.py: not drawn, only for the yes/no test
for f in("run_list.log","run_list2.log","run_y.log"):
  for l in open(f):
    if l[0]=="[":
      r=json.loads(l)
      if r[3]=="ENUF": OLD[tuple(r[:3])]=r[4]; continue
      D.setdefault((r[0],r[1]),{}).setdefault(r[2],{})[N[r[3]]]=r[4:]
assert sum(map(len,D.values()))==104 and all(len(v)==3 for g in D.values() for v in g.values())
T={}
for l in open("../tree/enuf2.tsv"):   # ENUF2 = stop after two changes
  w=l.split("\t")
  if w[0]=="holdout":
    k=[k for k in("SE","non-SE") if w[1] in D["opt",k]][0]; d=D["opt",k][w[1]]
    if w[2]=="2": d["ENUF2"]=[float(w[3]),0,float(w[4])]
    if w[2]=="enuf": assert abs(d["y.py"][0]-float(w[3]))<.01
for (t,_),g in D.items():
  for d in g.values(): d["ENUF5" if t=="opt" else "ENUF"]=d.pop("y.py")
rows=(("reg","regression","100 (1 - MAE/MAE0)",-40,104),
      ("cls","classification","macro AUC",0,104),("opt","optimization","win gain",-20,155))
fig,axs=plt.subplots(3,2,figsize=(11,8.5))
for row,(t,name,yl,lo,hi) in zip(axs,rows):
  for ax,s in zip(row,("SE","non-SE")):
    F=sorted(D[t,s].values(),key=lambda v:v["TabICL"][0])
    me="ENUF5" if t=="opt" else "ENUF"; V={k:[v[k][0] for v in F] for k in C if k in F[0]}; rk=rank({k:[-x for x in V[k]] for k in V})
    assert min(map(min,V.values()))>=lo
    for k in sorted(V,key=lambda k:-st.mean(V[k])):
      lb=f"{k}  {st.mean(V[k]):.0f}$\\pm${st.stdev(V[k]):.0f}  (rank {rk[k]})"
      if t=="opt": lb+=f" ({int(round(st.mean(v[k][2] for v in F),1))} changes)"
      if k!=me: lb+=f"  {me} {st.median(e-x for e,x in zip(V[me],V[k])):+.1f}"
      ax.plot(range(len(F)),V[k],color=C[k][0],lw=C[k][1],marker="o",ms=2.2,label=lb)
    print(name,s,len(F),{k:round(st.mean(V[k]),1) for k in V},rk)
    U={k:v for k,v in V.items() if k!="ENUF2"}; r3=rank({k:[-x for x in U[k]] for k in U}); names=sorted(D[t,s],key=lambda n:D[t,s][n]["TabICL"][0]); U[me]=[OLD[t,s,n] for n in names]; ro=rank({k:[-x for x in U[k]] for k in U})
    print("   frozen enuf.py: mean %.1f rank %d"%(st.mean(U[me]),ro[me]),"| rank no worse:",r3[me]<=ro[me]); T.setdefault(t,[]).extend(a-b for a,b in zip(V[me],U[me]))
    ax.set_title(f"{name}, {s} data ({len(F)} sets)",loc="left",fontsize=10)
    ax.set_ylabel(yl); ax.set_ylim(lo,hi); ax.set_xlim(-.7,len(F)-.3)
    if t=="opt": ax.set_yticks(range(-20,101,20))
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.grid(axis="y",color="#000",alpha=.18,lw=.5)
    ax.legend(loc="upper left" if t=="opt" else "lower right",framealpha=.85,edgecolor="none",fontsize=7,labelspacing=.2)
    for q in("top","right"): ax.spines[q].set_visible(False)
for ax in axs[-1]: ax.set_xlabel("data sets, sorted by TabICL")
fig.text(.01,.008,
 "The 104 holdout problems: none was used to design ENUF, which was frozen before this run. More is better in every panel.\n"
 "Legend: mean $\\pm$ sd (statistical rank within the panel); optimization adds mean attributes changed (rounded down); "
 "last number = median gap from ENUF (or ENUF5) to that rival, over the panel's data sets.\n"
 "All three learners used the same rows: at most 4000 to train; for optimization, 50 labels and at most max(5, |x|/3) changes (ENUF2: at most two).",
 fontsize=7.5,color="#444")
fig.tight_layout(rect=(0,.07,1,1)); fig.savefig("../charts/holdtree.pdf"); print("wrote ../charts/holdtree.pdf")
for t,d in T.items(): print(t,len(d),"y.py - enuf.py: mean %+.2f +- %.2f"%(st.mean(d),st.stdev(d)/len(d)**.5),"| within 1 point:",st.mean(d)>=-1)
