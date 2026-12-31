import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf/attic/exp/unify")); sys.argv=["x"]
from enuf_rq import *
S=os.path.dirname(os.path.abspath(__file__))+"/"
A={}
for f in("rq5_new.tsv","rq5x.tsv"):
  for r in saved(S+f): A.setdefault((r[1],r[2],r[4]),{})[r[3]]=r[5]
cols=[(t,k) for t in("classify","regress","optimize") for k in("se","nonse")]
groupsR=[("parts",[("no tree","just column bins"),("no column bins","just tree bins"),("no snapping","do not snap")]),
("columns used",[("1","top 1 column"),("3","top 3 columns"),("all","all columns")]),
("BINS = 7",[("3","3 bins"),("16","16 bins")]),("LEAF = 3",[("1","1 row per leaf"),("10","10 rows per leaf")]),
("BUDGET = 50",[(x,f"BUDGET={x}") for x in("25","100","200")]),
("FEW = 20",[("0","trust small bins"),("5","FEW=5"),("80","FEW=80")]),
("RATE = 0.5",[("0.25","RATE=0.25"),("1","RATE=1")]),("KRATE = 0.1",[("0.05","KRATE=0.05"),("0.2","KRATE=0.2")]),
("ROUNDS = 5",[("1","1 round"),("20","20 rounds")]),("TOP = 5",[("3","TOP=3"),("10","TOP=10")]),("PART = 3",[("2","PART=2"),("5","PART=5"),("none","top 5 columns")])]
def cell(t,k,a):
  d=A.get((t,k,a)); e=A[t,k,"ENUF"]
  if not d: return "--"
  m=mean(d[f]-e[f] for f in e); r=rank({"ENUF":[-v for v in e.values()],a:[-v for v in d.values()]}); low=r[a]>r["ENUF"]
  x=f"{m:+.1f}"; x="0.0" if x in("+0.0","-0.0") else x
  return (f"$\\mathbf{{{x}}}$" if low else f"${x}$")
out=["data sets & "+" & ".join(str(len(A[t,k,"ENUF"])) for t,k in cols)+"\\\\","ENUF's score & "+" & ".join(f"{mean(A[t,k,'ENUF'].values()):.1f}" for t,k in cols)+"\\\\"]
for g,rs in groupsR:
  first=True; out.append("\\midrule")
  nm=g if "=" not in g else "{\\tt %s}${=}%s$"%tuple(x.strip() for x in g.split("="))
  if g=="parts":
    for l,a in rs: out.append(l+" & "+" & ".join(cell(t,k,a) for t,k in cols)+"\\\\")
  else:
    for l,a in rs:
      out.append((nm+": " if first else "\\hspace{1.2em}or ")+l+" & "+" & ".join(cell(t,k,a) for t,k in cols)+"\\\\"); first=False
open(S+"abrows.tex","w").write("\n".join(out)+"\n"); print("\n".join(out))
print("=====")
for (t,k) in cols:
  e=A[t,k,"ENUF"]
  for (t1,k1,a),d in A.items():
    if (t1,k1)==(t,k):
      r=rank({"ENUF":[-v for v in e.values()],a+"_":[-v for v in d.values()]})
      if r[a+"_"]<r["ENUF"]: print("BETTER RANK",t,k,a)
      assert set(d)==set(e),(t,k,a)
for f in("rq5_new.tsv","rq5x.tsv"):
  G={}
  for r in saved(S+f):
    if r[1]=="optimize": G.setdefault(r[4],{}).setdefault(r[2],[]).append(r[7])
  for a,g in G.items(): print(f"{a:18}",{k:round(mean(v),1) for k,v in g.items()})
