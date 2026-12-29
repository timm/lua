import json,os,sys,statistics as st
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev/etc/exp"))
from all import se,jl,rank
import matplotlib,matplotlib.ticker; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":9}); R={r["file"]:r for r in map(json.loads,open("res3.json"))}; fs=sorted(R)
C={"TabICL":("#111111",1.2,"-"),"LightGBM":("#2563a8",1.1,"-"),"walk, then gaps":("#d98200",2,"-"),"gaps only":("#1a9e77",1.5,"--")}
fig,axs=plt.subplots(3,2,figsize=(11,8.5))
for row,k in zip(axs,(2,4,8)):
  V={n:jl("opt.out",n) for n in("TabICL","LightGBM")}; H={n:jl("opt.out",n+"_chg") for n in V}
  for n,a in(("walk, then gaps",f"rnd.walk+gap3.k{k}"),("gaps only",f"rnd.gap3.k{k}")): V[n]={f:R[f][a] for f in fs}; H[n]={f:R[f][a+"_chg"] for f in fs}
  print("k",k,"all",{n:(round(st.mean(V[n][f] for f in fs),1),round(st.mean(H[n][f] for f in fs),1)) for n in V},rank({n:[-v[f] for f in fs] for n,v in V.items()}))
  for ax,(s,want) in zip(row,(("SE",True),("non-SE",False))):
    o=sorted([f for f in fs if se(f)==want],key=V["TabICL"].get); g=lambda n:[V[n][f] for f in o]; rk=rank({n:[-x for x in g(n)] for n in V}); print("  ",s,{n:(round(st.mean(g(n)),1),rk[n]) for n in V},"min",round(min(x for n in V for x in g(n))))
    for n in sorted(V,key=lambda n:-st.mean(g(n))):
      ax.plot(range(len(o)),g(n),color=C[n][0],lw=C[n][1],ls=C[n][2],marker="o",ms=2.2,label=f"{n}  {st.mean(g(n)):.0f}$\\pm${st.stdev(g(n)):.0f}  (rank {rk[n]}, {st.mean(H[n][f] for f in o):.1f} changes)")
    ax.set_title(f"k = {k}, {s} data ({len(o)} sets)",loc="left",fontsize=10); ax.set_ylabel("win gain"); ax.set_ylim(-75 if want else -20,104); ax.set_yticks(range(0,101,20)); ax.set_xlim(-.7,len(o)-.3)
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); ax.grid(axis="y",color="#000",alpha=.18,lw=.5); ax.legend(loc="lower right" if want else "upper left",frameon=False,fontsize=8,labelspacing=.25)
    for q in("top","right"): ax.spines[q].set_visible(False)
for ax in axs[-1]: ax.set_xlabel("data sets, sorted by TabICL")
fig.text(.01,.008,"Optimization: mean win gain, more is better. One tree, 45 labels, leaf = 3. Legend: mean ± sd (statistical rank within the panel, mean attributes changed).\nTabICL and LightGBM: published runs, the same in every row; k does not apply to them.",fontsize=7.5,color="#444")
fig.tight_layout(rect=(0,.04,1,1)); fig.savefig(os.path.expanduser("~/tmp/plan_k.pdf")); fig.savefig("k.png",dpi=120)
