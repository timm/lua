# Make unseen optimization tables, for one final test of enuf.py. Do NOT
# tune on these. Writes data/*.csv (moot style: Upper=number, -=minimize).
#   re_*   : 16 engineering formulas (Tanabe & Ishibuchi, MIT license)
#   dtlz*, wfg* : 3 goals, 20 inputs (from pymoo)
#   xz_*, lrzip_*, z3_* : real measurements, one table per workload
# Usage: ~/.venvs/tabicl/bin/python make.py
RE="https://raw.githubusercontent.com/ryojitanabe/reproblems/7876b4e465eac381a256e461d1310b8bb2b92846/"
WC="https://raw.githubusercontent.com/AI-4-SE/workload_coverage_companion/78d3b69514aa7e1a34ef20d939952fadf70541b8/dashboard/resources/"
import csv,os,sys,urllib.request,warnings
import numpy as np
from pymoo.problems import get_problem
N,SEED=10000,1; warnings.filterwarnings("ignore")
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("src",exist_ok=True); os.makedirs("data",exist_ok=True)
def get(url,to):
  if not os.path.exists("src/"+to): urllib.request.urlretrieve(url,"src/"+to)
  return "src/"+to
def save(name,X,Y,lo=None):
  "write a table; report goals that hardly vary"
  with open(f"data/{name}.csv","w",newline="") as fp:
    w=csv.writer(fp); w.writerow([f"X{i+1}" for i in range(X.shape[1])]+[f"F{i+1}-" for i in range(Y.shape[1])])
    w.writerows([["%.6g"%v for v in r] for r in np.hstack([X,Y])])
  mode=[max(np.unique(y,return_counts=True)[1])/len(y) for y in Y.T]
  print(f"{name:7} rows {len(X)} inputs {X.shape[1]} goals {Y.shape[1]}",
        "" if lo is None else "below published ideal: %d"%(Y<lo-1e-3*abs(lo)-1e-9).any(1).sum(),
        " ".join(f"F{i+1} is {100*m:.0f}% one value" for i,m in enumerate(mode) if m>.05))
def sample(f,lo,hi):
  "N uniform rows; skips any row the formula cannot score"
  rng=np.random.default_rng(SEED); X,Y,bad=[],[],0
  while len(X)<N:
    x=rng.uniform(lo,hi); y=np.asarray(f(x),float)
    if np.isfinite(y).all(): X.append(x); Y.append(y)
    else: bad+=1
  if bad: print("   skipped",bad,"unscorable rows")
  return np.array(X),np.array(Y)
get(RE+"reproblem_python_ver/reproblem.py","reproblem.py"); sys.path.insert(0,"src"); import reproblem
for k in "21 22 23 24 25 31 32 33 34 35 36 37 41 42 61 91".split():
  p=getattr(reproblem,"RE"+k)(); ideal=np.loadtxt(get(RE+f"ideal_nadir_points/ideal_point_RE{k}.dat",f"ideal{k}"))
  save("re_"+k,*sample(p.evaluate,p.lbound,p.ubound),ideal)
for k in [f"dtlz{i}" for i in range(1,8)]+[f"wfg{i}" for i in range(1,10)]:
  p=get_problem(k,n_var=20,n_obj=3); X=np.random.default_rng(SEED).uniform(p.xl,p.xu,(N,20)); save(k,X,p.evaluate(X))
for s in("xz","lrzip","z3"):
  opts={r["config_id"]:r for r in csv.DictReader(open(get(WC+s+"/sample.csv",s+".sample")))}; T={}
  cols=[c for c in next(iter(opts.values())) if c!="config_id"]; vals={c:{r[c] for r in opts.values()} for c in cols}
  cols=[c for c in cols if len(vals[c])>1]; head=[(c[0].upper() if len(vals[c])>2 else c[0].lower())+c[1:] for c in cols]
  miss=0
  for r in csv.DictReader(open(get(WC+s+"/measurements.csv",s+".measure"))):
    if r["config_id"] not in opts or not r["time"] or not r["max-resident-set-size"]: miss+=1; continue
    T.setdefault(r["workload"],[]).append([opts[r["config_id"]][c] for c in cols]+[r["time"],r["max-resident-set-size"]])
  for i,(w,rows) in enumerate(sorted(T.items())):
    with open(f"data/{s}_{i+1:02}.csv","w",newline="") as fp: csv.writer(fp).writerows([head+["Time-","Mem-"]]+rows)
    y=np.array([[float(v) for v in r[-2:]] for r in rows]); print(f"{s}_{i+1:02} {w[:34]:34} rows {len(rows)} inputs {len(cols)} time {y[:,0].min():.3g}..{y[:,0].max():.3g} ({len(set(y[:,0]))} values) mem {y[:,1].min():.3g}..{y[:,1].max():.3g} rho {np.corrcoef(y.T)[0,1]:+.2f}")
  if miss: print("  ",s,"rows without options or scores:",miss)
