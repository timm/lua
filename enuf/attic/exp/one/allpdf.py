# Make charts/all.pdf: this repo's enuf.py against the old TabICL and
# LightGBM runs on all three tasks. (For the other optimizers, i.e. SA,
# NSGA3, XTREE, DiCE, revise, add their names to RIVALS.)
# Usage: ~/.venvs/tabicl/bin/python allpdf.py [version], one of:
#   snap : enuf.py now: as third, but plans only write values seen in the
#          labelled rows (default)
#   short: as snap, but limited to enuf.strategy's columns, the same few for
#          every row (scores from short.py; writes ../charts/short.pdf)
#   third: distinguish, sort, apply the top max(5,|x|/3)
#   top5 : as third, but always the top five
#   cut  : enuf.py: regress = tree, classify = points, plan = walk + fill
#   new  : as cut, before regress lost its points and classify its tree
import json,sys,statistics as st
from lib4 import match,se,CLS,REG,rank
from all import jl
import matplotlib,matplotlib.ticker; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":9})
C={"TabICL":("#111111",1.2),"LightGBM":("#2563a8",1.1),"enuf":("#d98200",2),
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
  V["enuf"]={f:r[match(f,r)] for f in S}; return V
P={r["file"]:r for r in map(json.loads,open("../plan/"+PLAN))}
O={"enuf":{f:P[f][KEY] for f in P}}
G={"enuf":{f:P[f][KEY+"_chg"] for f in P}}
RIVALS=("TabICL","LightGBM")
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
        lb+=f" ({st.mean(H[k][f] for f in o):.1f} changes)"
      ax.plot(range(len(o)),g(k),color=C[k][0],lw=C[k][1],marker="o",
              ms=2.2,label=lb)
    ax.set_title(f"{name}, {s} data ({len(o)} sets)",loc="left",fontsize=10)
    ax.set_ylabel(yl); ax.set_ylim(lo,130 if H else 104)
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
 "More is better in every panel. Legend: mean $\\pm$ sd (statistical rank "
 "within the panel); optimization adds mean attributes changed.\n"
 +("enuf: find each attribute's effect (regression: a tree; classification: points; optimization: a tree from "+("50" if VER in("snap","short") else "45")+" labels"+("; 7 bins" if VER in("snap","short") else "")+"), then use the largest "+("max(5, |x|/3)" if VER!="top5" else "five")+"."+(" Plans only write values seen in those labels." if VER in("snap","short") else "")+("\nHere, each data set gets one fixed list of attributes, used for all its rows." if VER=="short" else "")+"\n"
 if VER in("snap","short","third","top5") else "enuf ("+VER+"): this repo's enuf.py, "+("after" if VER=="cut" else "before")+" the cuts to regress and classify. Optimization: one tree from 45 labels; walk, then fill.\n")+
 "TabICL, LightGBM: scores from earlier runs.\n"
 +("For optimization, TabICL and LightGBM had 45 labels, not 50.\n" if VER in("snap","short") else "")+
 ("" if RIVALS==("TabICL","LightGBM") else "A few optimization points fall below the -20 floor and are clipped."),
 fontsize=7.5,color="#444")
fig.tight_layout(rect=(0,.07,1,1))
OUT="../charts/"+("short" if VER=="short" else "all")+".pdf"
fig.savefig(OUT); print("wrote",OUT)
