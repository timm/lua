import json,os,sys,statistics as st
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev/etc/exp"))
from all import se,jl
A,B,N=[{r["file"]:r for r in map(json.loads,open(f"res{i}.json"))} for i in(3,8,9)]; PY={r["file"]:r for r in map(json.loads,open("res11.json"))}; fs=sorted(A)
X={f:sum(s.strip()[-1] not in "+-!X" for s in open(open(f"in/{f}.txt").readline().strip()).readline().rstrip("\n").split(",")) for f in fs}
g=lambda f,k,s:A[f][f"rnd.walk+gap3.k{k}{s}"]
P={n:(lambda f,s,D={"":jl("opt.out",n),"_chg":jl("opt.out",n+"_chg")}:D[s][f]) for n in("TabICL","LightGBM")}
rows={"walk only":lambda f,s:g(f,0,s),"k=4":lambda f,s:g(f,4,s),"4/8":lambda f,s:g(f,4 if X[f]<=10 else 8,s),"gap .1":lambda f,s:B[f]["gap.a0.1"+s],"gap .5":lambda f,s:B[f]["gap.a0.5"+s],"NEW gap*y .1 (tree.lua)":lambda f,s:N[f]["lua"+s],"gap*y .2":lambda f,s:B[f]["gap*y.a0.2"+s],"change all":lambda f,s:g(f,99,s),**P}
def cell(fn,F): return st.mean(fn(f,"") for f in F),st.mean(fn(f,"_chg") for f in F),st.mean(100*fn(f,"_chg")/X[f] for f in F)
if __name__=="__main__":
  for n,fn in rows.items(): print(f"{n:25}",*["%.0f (%.0f, %.0f%%)"%cell(fn,F) for F in([f for f in fs if se(f)],[f for f in fs if not se(f)],fs)],sep=" | ")
