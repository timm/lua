# As allpdf.py, for y.py: every task grows one tree, then postprocesses it.
# Design data only, never the holdout. Scores from ../tree/three.py.
# Usage: ~/.venvs/tabicl/bin/python treepdf.py; writes ../charts/tree.pdf
import json,sys,statistics as st
from lib4 import match,se,CLS,REG,rank
from all import jl
import matplotlib,matplotlib.ticker; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":9})
C={"TabICL":("#111111",1.2),"LightGBM":("#2563a8",1.1),"ENUF":("#c22f2f",2),"ENUF5":("#c22f2f",2),"ENUF2":("#d98200",1.4),
   "SA":("#1a9e77",1),"NSGA3":("#7b5aa6",1),"XTREE":("#c2527f",1),
   "DiCE":("#8a8a3a",1),"revise":("#999999",1)}
VER=sys.argv[1] if len(sys.argv)>1 else "snap"
PLAN,KEY=dict(snap=("snap7.json","py"),short=("short7.json","py"),third=("pipe.json","x3"),top5=("pipe.json","top5")).get(VER,("new.json","py"))
R={}
for l in open(dict(snap="seven",short="short7").get(VER,VER)+".score"):
  w=l.split("\t"); R.setdefault(w[0],{})[w[1]]=float(w[2])
def pred(t,task):
  "old TabICL + LightGBM vectors, plus enuf from new.score"
  r=R[task]; S=t["sets"]
  V={k:dict(zip(S,v)) for k,v in t["V"].items() if k!="enuf rules"}
  q=R["y"][task]; V["ENUF"]={f:q[match(f,q)] for f in S}; return V
N={}
for l in open("../tree/three.tsv"):
  w=l.rstrip("\n").split("\t")
  if w[2]=="y": N.setdefault(w[0],{})[w[1]]=(float(w[3]),float(w[5]))
R["y"]={t:{f:v[0] for f,v in d.items()} for t,d in N.items()}
P={r["file"]:r for r in map(json.loads,open("../plan/"+PLAN))}
O={}; G={}
RIVALS=("TabICL","LightGBM")
for i,H in enumerate((O,G)): H["ENUF5"]={f:N["optimize"][match(f,N["optimize"])][i] for f in P}
E={}   # ENUF2 = stop after two changes; see ../tree/enuf2.py
for l in open("../tree/enuf2.tsv"):
  w=l.split("\t")
  if w[0]=="design": E.setdefault(w[2],{})[w[1]]=(float(w[3]),float(w[4]))
B=lambda f:f.split("/")[-1].removesuffix(".csv")
for i,H in enumerate((O,G)): H["ENUF2"]={f:E["2"][B(f)][i] for f in P}
print("ENUF5, two runs: max difference",max(abs(E["enuf"][B(f)][0]-O["ENUF5"][f]) for f in P))
for k in RIVALS:
  O[k]=jl("opt.out",k); G[k]=jl("opt.out",k+"_chg")
rows=(("regression","100 (1 - MAE/MAE0)",pred(REG,"regress"),{},-40),
      ("classification","macro AUC",pred(CLS,"classify"),{},0),
      ("optimization","win gain",O,G,-20))
fig,axs=plt.subplots(3,2,figsize=(11,8.5))
for row,(name,yl,V,H,lo) in zip(axs,rows):
  fs=sorted(set.intersection(*map(set,V.values())))
  for ax,(s,want) in zip(row,(("SE",True),("non-SE",False))):
    o=sorted([f for f in fs if se(f)==want],key=V["TabICL"].get)
    g=lambda k:[V[k][f] for f in o]
    rk=rank({k:[-x for x in g(k)] for k in V})
    print(name,s,len(o),
          {k:(round(st.mean(g(k)),1),rk[k]) for k in V})
    for k in sorted(V,key=lambda k:-st.mean(g(k))):
      lb=f"{k}  {st.mean(g(k)):.0f}$\\pm${st.stdev(g(k)):.0f}  (rank {rk[k]})"
      if H and None not in[H[k].get(f) for f in o]:
        lb+=f" ({int(round(st.mean(H[k][f] for f in o),1))} changes)"
      ax.plot(range(len(o)),g(k),color=C[k][0],lw=C[k][1],marker="o",
              ms=2.2,label=lb)
    ax.set_title(f"{name}, {s} data ({len(o)} sets)",loc="left",fontsize=10)
    ax.set_ylabel(yl); ax.set_ylim(lo,155 if H else 104)
    if H: ax.set_yticks(range(-20,101,20))
    ax.set_xlim(-.7,len(o)-.3)
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.grid(axis="y",color="#000",alpha=.18,lw=.5)
    ax.legend(loc="lower right" if name=="classification" or
              (name=="regression" and want) else "upper left",frameon=bool(H),framealpha=.85,
              edgecolor="none",fontsize=7,labelspacing=.2,
              ncols=1)
    for q in("top","right"): ax.spines[q].set_visible(False)
for ax in axs[-1]: ax.set_xlabel("data sets, sorted by TabICL")
fig.text(.01,.008,
 "More is better in every panel. Legend: mean $\\pm$ sd (statistical rank within the panel); optimization adds mean attributes changed (rounded down).\n"
 "ENUF: grow one tree for every task (7 bins). Then add its steps (regression), add half its steps plus points on its cuts (classification), or move to its best leaf (optimization).\n"
 "ENUF and ENUF5 use the largest max(5, |x|/3) effects. ENUF2 stops after two changes. Design data only: no holdout data here.\n"
 "TabICL, LightGBM: scores from earlier runs. For optimization, they had 45 labels, not 50. Win gain for ENUF: same folds and rows; its 1NN judge was recoded.",
 fontsize=7.5,color="#444")
fig.tight_layout(rect=(0,.07,1,1))
OUT="../charts/tree.pdf"
fig.savefig(OUT); print("wrote",OUT)
