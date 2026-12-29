from lib4 import *
from all import jl
import matplotlib,matplotlib.ticker; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":9})
C={"TabICL":("#111111",1.2),"LightGBM":("#2563a8",1.1),"enuf rules":("#b03a48",1.2),"points+tree":("#d98200",2)}
R={}
for l in open("py.score"):
  w=l.split("\t"); R.setdefault(w[0],{})[w[1]]=(float(w[2]),0)
def pred(t,task,lf):
  r=R[task]; S=t["sets"]; V={k:dict(zip(S,v)) for k,v in t["V"].items()}
  for k,i in(("points+tree",0),("enuf rules",1)): V[k]={f:r[match(f,r)][i] for f in S}
  return V
P={"TabICL":jl("opt.out","TabICL"),"LightGBM":jl("opt.out","LightGBM"),"enuf rules":jl("opt.out","rules"),
   "points+tree":{r["file"]:r["py"] for r in map(json.loads,open("../plan/res11.json"))}}
rows=(("regression","100 (1 - MAE/MAE0)",pred(REG,"regress","3"),-40),("classification","macro AUC",pred(CLS,"classify","10"),0),("optimization","win gain",P,-20))
os.chdir("../plan"); sys.path.insert(0,"."); import tab; os.chdir("../one")
fig,axs=plt.subplots(3,2,figsize=(11,8.5))
for row,(name,yl,V,lo) in zip(axs,rows):
  V.pop("enuf rules"); fs=sorted(set.intersection(*map(set,V.values())))
  for ax,(s,want) in zip(row,(("SE",True),("non-SE",False))):
    o=sorted([f for f in fs if se(f)==want],key=V["TabICL"].get); g=lambda k:[V[k][f] for f in o]
    rk=rank({k:[-x for x in g(k)] for k in V}); assert all(x>=lo for k in V for x in g(k)),(name,s)
    print(name,s,len(o),{k:(round(st.mean(g(k)),1),rk[k]) for k in V})
    for k in sorted(V,key=lambda k:-st.mean(g(k))):
      ax.plot(range(len(o)),g(k),color=C[k][0],lw=C[k][1],marker="o",ms=2.2,label=f"{k}  {st.mean(g(k)):.0f}$\\pm${st.stdev(g(k)):.0f}  (rank {rk[k]})"+(" (%.0f, %.0f%%)"%tab.cell({**tab.P,"points+tree":lambda f,s:tab.PY[f]["py"+s]}[k],o)[1:] if name=="optimization" else ""))
    ax.set_title(f"{name}, {s} data ({len(o)} sets)",loc="left",fontsize=10); ax.set_ylabel(yl)
    ax.set_ylim(lo,104); ax.set_xlim(-.7,len(o)-.3); ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.grid(axis="y",color="#000",alpha=.18,lw=.5); ax.legend(loc="upper left" if name!="classification" and not want else "lower right",frameon=False,fontsize=8,labelspacing=.25)
    for q in("top","right"): ax.spines[q].set_visible(False)
for ax in axs[-1]: ax.set_xlabel("data sets, sorted by TabICL")
fig.text(.01,.008,"More is better in every panel. Legend: mean ± sd (statistical rank within the panel). Optimization adds (mean attributes changed, mean percent of all attributes).\n"
 "points+tree: points + one tree (points.py) for the top two rows; for optimization, one tree, 45 labels (tree.py):\nwalk to the best leaf, then close gaps, skipping any where gap * effect on y is under 20% of the largest. TabICL, LightGBM: published runs.",fontsize=7.5,color="#444")
fig.tight_layout(rect=(0,.055,1,1)); fig.savefig(os.path.expanduser("~/tmp/all_py.pdf")); fig.savefig("page.png",dpi=120)
