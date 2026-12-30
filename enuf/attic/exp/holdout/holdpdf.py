# Make ../charts/holdout.pdf: like all.pdf, but for the 104 holdout problems.
# Reads run_list.log, then run_list2.log (which overrides it; see NOTES).
# Usage: ~/.venvs/tabicl/bin/python holdpdf.py
import json,sys,os,statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,"../../..")
from enuf_eg import rank
import matplotlib,matplotlib.ticker; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":9})
C={"TabICL":("#111111",1.2),"LightGBM":("#2563a8",1.1),"enuf":("#d98200",2)}
N={"tabicl":"TabICL","lgbm":"LightGBM","ENUF":"enuf"}
D={}
for f in("run_list.log","run_list2.log"):
  for l in open(f):
    if l[0]=="[":
      r=json.loads(l); D.setdefault((r[0],r[1]),{}).setdefault(r[2],{})[N[r[3]]]=r[4:]
assert sum(map(len,D.values()))==104 and all(len(v)==3 for g in D.values() for v in g.values())
rows=(("reg","regression","100 (1 - MAE/MAE0)",-40,104),
      ("cls","classification","macro AUC",0,104),("opt","optimization","win gain",-20,130))
fig,axs=plt.subplots(3,2,figsize=(11,8.5))
for row,(t,name,yl,lo,hi) in zip(axs,rows):
  for ax,s in zip(row,("SE","non-SE")):
    F=sorted(D[t,s].values(),key=lambda v:v["TabICL"][0])
    V={k:[v[k][0] for v in F] for k in C}; rk=rank({k:[-x for x in V[k]] for k in V})
    assert min(map(min,V.values()))>=lo
    for k in sorted(V,key=lambda k:-st.mean(V[k])):
      lb=f"{k}  {st.mean(V[k]):.0f}$\\pm${st.stdev(V[k]):.0f}  (rank {rk[k]})"
      if t=="opt": lb+=f" ({st.mean(v[k][2] for v in F):.1f} changes)"
      if k!="enuf": lb+=f"  enuf {st.median(e-x for e,x in zip(V['enuf'],V[k])):+.1f}"
      ax.plot(range(len(F)),V[k],color=C[k][0],lw=C[k][1],marker="o",ms=2.2,label=lb)
    print(name,s,len(F),{k:round(st.mean(V[k]),1) for k in V},rk)
    ax.set_title(f"{name}, {s} data ({len(F)} sets)",loc="left",fontsize=10)
    ax.set_ylabel(yl); ax.set_ylim(lo,hi); ax.set_xlim(-.7,len(F)-.3)
    if t=="opt": ax.set_yticks(range(-20,101,20))
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.grid(axis="y",color="#000",alpha=.18,lw=.5)
    ax.legend(loc="upper left" if t=="opt" else "lower right",framealpha=.85,edgecolor="none",fontsize=7,labelspacing=.2)
    for q in("top","right"): ax.spines[q].set_visible(False)
for ax in axs[-1]: ax.set_xlabel("data sets, sorted by TabICL")
fig.text(.01,.008,
 "The 104 holdout problems: none was used to design enuf, which was frozen before this run. More is better in every panel.\n"
 "Legend: mean $\\pm$ sd (statistical rank within the panel); optimization adds mean attributes changed; "
 "last number = enuf's median gap to that rival, over the panel's data sets.\n"
 "All three learners used the same rows: at most 4000 to train; for optimization, 50 labels and at most max(5, |x|/3) changes.",
 fontsize=7.5,color="#444")
fig.tight_layout(rect=(0,.07,1,1)); fig.savefig("../charts/holdout.pdf"); print("wrote ../charts/holdout.pdf")
