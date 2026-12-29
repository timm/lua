# Build the final unseen test: about 30 tables per task. Do NOT tune on it.
# Run make.py first. Writes final/{opt,reg,cls}/*.csv and final/list.tsv.
# Left out beforehand: anything already in moot (by name or by shape), over
# 100 inputs, or (RE24, RE61) with a goal that is 90% one value.
# Usage: ~/.venvs/tabicl/bin/python pick.py
WC="https://raw.githubusercontent.com/AI-4-SE/workload_coverage_companion/78d3b69514aa7e1a34ef20d939952fadf70541b8/dashboard/resources/"
import csv,io,os,random,re,shutil,urllib.request,warnings,zipfile
import numpy as np, pandas as pd
from sklearn.datasets import fetch_openml
warnings.filterwarnings("ignore"); os.chdir(os.path.dirname(os.path.abspath(__file__)))
SEED,CAP=1,20000; LIST=[]
for d in("opt","reg","cls"): os.makedirs("final/"+d,exist_ok=True)
def head(s,num):
  "moot names: Upper=number, lower=symbol; must not end in a goal mark"
  s=re.sub(r"\W+","_",str(s)).strip("_") or "c"; s=s if s[0].isalpha() else "n"+s
  s=(s[0].upper() if num else s[0].lower())+s[1:]
  return s+("_" if s[-1]=="X" else "")
def save(task,name,df,goals,se,src):
  "goals: one class (cls), one number (reg), or many numbers (opt)"
  df=df[df[list(goals)].notna().all(axis=1)]; n0=len(df)
  if n0>CAP: df=df.sample(CAP,random_state=SEED)
  xs=[c for c in df if c not in goals and df[c].nunique()>1]; assert len(xs)<=100,(name,len(xs))
  num=lambda c:pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])
  H=[head(c,num(c) and (df[c].nunique()>2)) for c in xs]+[head(c,task!="cls")+("-" if task=="opt" else "!") for c in goals]
  assert len(set(H))==len(H),name
  f=lambda v:"?" if pd.isna(v) else re.sub(r"[,\r\n\"]+",";",str(v)).strip() or "?"
  with open(f"final/{task}/{name}.csv","w") as fp:
    fp.write(",".join(H)+"\n"); [fp.write(",".join(map(f,r))+"\n") for r in df[xs+list(goals)].itertuples(index=False)]
  k=df[list(goals)[0]].nunique() if task=="cls" else len(goals)
  LIST.append((task,"SE" if se else "non-SE",name,len(df),len(xs),k,src)); print(*LIST[-1],"" if n0==len(df) else f"(of {n0})",sep="\t",flush=True)
def oml(task,i,se=False,goals=None):
  try: oml1(task,i,se,goals)
  except Exception as e: print('FAILED',task,i,repr(e)[:200],flush=True)
def oml1(task,i,se,goals):
  b=fetch_openml(data_id=i,as_frame=True,parser="liac-arff"); df=b.frame; t=goals or [b.target.name]
  save(task,re.sub(r"\W+","_",b.details["name"]),df,{c:"!" if task=="cls" else "-" for c in t},se,f"openml:{i}")
def uci(path,file):
  "one table from inside a UCI zip file"
  z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://archive.ics.uci.edu/static/public/{path}.zip",timeout=300).read()))
  return pd.read_csv(z.open(next(n for n in z.namelist() if n.endswith(file) and "MACOSX" not in n)),sep="\t" if file.endswith("tsv") else ",")
def system(s):
  "options joined to measurements"
  g=lambda f:pd.read_csv(WC+f"{s}/{f}.csv"); return g("sample").merge(g("measurements"),on="config_id").drop(columns="config_id")
draw=lambda xs,n:sorted(random.Random(SEED).sample(sorted(xs),n))
# -- optimization ----------------------------------------------------------
for k in["re_"+x for x in "21 22 23 25 31 32 33 34 35 36 37 41 42 91".split()]+["dtlz1","dtlz2","dtlz7"]+[f"wfg{i}" for i in range(4,10)]:
  shutil.copy(f"data/{k}.csv","final/opt/"); h=open(f"data/{k}.csv").readline().strip().split(","); g=sum(s[-1]=="-" for s in h); LIST.append(("opt","non-SE",k,10000,len(h)-g,g,"formula"))
for s in("xz","lrzip","z3"):
  d=system(s)
  for w in draw(set(d.workload),2):
    e=d[d.workload==w]; save("opt",f"{s}_"+re.sub(r"\W+","_",w)[:16],e.drop(columns=[c for c in("workload","partition","kernel-time","user-time","avg-resident-set-size","avg-mem-use") if c in e]),{"time":"-","max-resident-set-size":"-"},True,"AI-4-SE")
d=uci("335/online+video+characteristics+and+transcoding+time+dataset","transcoding_mesurment.tsv").drop(columns="id")
save("opt","video_transcoding",d,{"umem":"-","utime":"-"},True,"uci:335")
# -- regression ------------------------------------------------------------
for s in("jump3r","kanzi","batik","h2"):
  d=system(s); y="throughput" if s=="h2" else "time"
  for w in draw(set(d.workload),2): save("reg",f"{s}_"+re.sub(r"\W+","_",w)[:16],d[d.workload==w].drop(columns="workload"),{y:"-"},True,"AI-4-SE")
d=uci("440/sgemm+gpu+kernel+performance","sgemm_product.csv"); r=[c for c in d if c.lower().startswith("run")]; save("reg","sgemm_gpu",d.drop(columns=r[1:]),{r[0]:"-"},True,"uci:440")
for i in draw([41021,44957,44958,44959,44960,44962,44963,44964,44969,44970,44973,44975,44976,44979,44983,44984,44987,44989,44990,44992,44993,44994,45012,45402,46907,46928,46931],20): oml("reg",i)
# -- classification --------------------------------------------------------
for i in(1046,1054,1056,1059,1060,1061,1062,1064,1065,1069,1071,1075,46969): oml("cls",i,True)
for i in draw([46905,46911,46916,46919,46920,46922,46924,46927,46929,46930,46932,46935,46937,46938,46940,46941,46947,46950,46955,46956,46960,46962,46963],15): oml("cls",i)
with open("final/list.tsv","w") as fp: fp.write("task\tkind\tname\trows\tinputs\tgoals_or_classes\tsource\n"); [fp.write("\t".join(map(str,r))+"\n") for r in LIST]
