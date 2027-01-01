# RQ3's scalability figure: secs per train/test pair vs cells read (design data).
# time_enuf.tsv = enuf under python3, one table at a time (enuf_rq.py).
import os, csv, math
import matplotlib; matplotlib.use("pdf")
import matplotlib.pyplot as plt
from statistics import linear_regression, correlation, median
here = os.path.dirname(os.path.abspath(__file__))
moot = os.path.expanduser("~/gits/moot/")
STYLE = {"TabICL": ("#eb6834","^"), "ENUF": ("#2a78d6","o"), "LightGBM": ("#4a3aa7","x")}

def read(f, tasks):
  for l in open(os.path.join(here, f)):
    r = l.rstrip().split("\t")
    if r[0]=="design" and r[1] in tasks and r[4] in STYLE: yield r[1],r[2],r[3],r[4],max(.0005, float(r[6]))  # times were saved to 3 decimals

def size(file, task, memo={}):
  if file not in memo:
    with open(moot+file) as f:
      rows = [r for r in csv.reader(f) if r]
    x = [s for s in rows[0] if s.strip()[-1] not in "+-!X"]
    memo[file] = len(rows)-1, len(x)
  n, x = memo[file]
  return x * (50 if task=="optimize" else min(4000, n//2))

D = [*read("time_enuf.tsv", ("classify","regress","optimize")),
     *read("../etc/rivals.tsv", ("classify","regress")),
     *read("rerun_TabICL_design.tsv", ("optimize",)), *read("rerun_LightGBM_design.tsv", ("optimize",))]
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Helvetica","Arial"],"font.size":7,"pdf.fonttype":42})
fig, axs = plt.subplots(1, 2, figsize=(3.5,2.1), sharey=True)
for ax,task in zip(axs, ("classify","regress")):  # optimization: later, not this paper
  for who,(col,mark) in STYLE.items():
    pts = [(size(f,t), s) for t,_,f,w,s in D if t==task and w==who]
    xs, ys = zip(*pts); X=[math.log10(x) for x in xs]; Y=[math.log10(y) for y in ys]
    m,b = linear_regression(X,Y)
    print(f"{task:9}{who:9} n={len(pts)} x={min(xs)}..{max(xs)} median={median(ys):.4f} max={max(ys):.2f} slope={m:.2f} r={correlation(X,Y):.2f}")
    kw = {} if mark=="x" else dict(edgecolors="white")
    ax.scatter(xs, ys, s=8, marker=mark, color=col, linewidths=.8 if mark=="x" else .3, alpha=.75, label=who, **kw)
    ends=[min(X),max(X)]; ax.plot([10**x for x in ends],[10**(m*x+b) for x in ends],color=col,lw=1.6)
  ax.set(xscale="log", yscale="log", xlabel="training rows × x columns")
  ax.set_title({"classify":"classification","regress":"regression","optimize":"optimization (50 rows)"}[task], fontsize=8)
  ax.grid(color="#e6e6e6", lw=.5); ax.set_axisbelow(True); ax.minorticks_off()
  if task=="optimize": ax.set_xticks([200,500,1000,2000], ["200","500","1000","2000"])
  for s in ("top","right"): ax.spines[s].set_visible(False)
axs[0].set_ylabel("secs per train/test pair")
fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=8)
fig.tight_layout(rect=(0,0,1,.92)); fig.savefig(os.path.join(here,"scale.pdf"))
