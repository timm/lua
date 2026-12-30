# ENUF2: optimize, but stop after the two best changes. Same rows and judge as
# three.py. Writes "design|holdout, set, arm, gain, changes, % of inputs".
# Run: ~/.venvs/tabicl/bin/python -B enuf2.py judge, after: pypy3 -B enuf2.py
import sys,os,json; D=os.path.dirname(os.path.abspath(__file__)); J=sys.argv[1:]==["judge"]; sys.argv=sys.argv[:1]
H=D+"/../holdout/"; W=[]
for f in sorted(os.listdir(D+"/../plan/in")):
  if f.endswith(".json"): W.append(("design",f[:-9],open(D+"/../plan/in/"+f[:-5]+".txt").readline().strip(),D+"/../plan/in/"+f,lambda q:q["train"][:50]))
for l in open(H+"final/list.tsv"):
  w=l.split("\t")
  if w[0]=="opt": W.append(("holdout",w[2],H+"final/opt/"+w[2]+".csv",H+"run_list/in/"+w[2]+".json",lambda q:q["rnd"]))
ARMS=("1","2","3","4","5","enuf"); TMP=os.environ["TMPDIR"]+"/enuf2_%s_%s.json"
if not J:
  sys.path.insert(0,D+"/../frozen2"); import y as T
  def top(k):
    def f(tree,e):
      most=k if k else max(T.the.top,T.ceil(len(tree.tbl.x)/T.the.part))
      return {at:e[at] for at in sorted(e,key=lambda at:-abs(e[at]))[:most] if e[at]}
    return f
  for s,n,file,fold,few in W:
    names,*R=T.csv(file); O={k:[] for k in ARMS}
    for q in json.load(open(fold)):
      t=T.Tbl([names,*[R[i] for i in few(q)]]); y=T.yfun(t)
      for k in ARMS: T.top=top(0 if k=="enuf" else int(k)); p=T.optimize(t,y); O[k]+=[p(R[i]) for i in q["todo"]]
    with open(TMP%(s,n),"w") as fp: json.dump(O,fp)
else:
  sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev")); sys.path.insert(0,D+"/../plan"); import mk,numpy as np; from data import Tbl,disty; from lib import csv
  for s,n,file,fold,_ in W:
    tbl=Tbl(csv(os.path.expanduser(file))); R=tbl.rows; v,d=mk.enc(tbl); A=np.array([v(r) for r in R]); ys=np.array([disty(tbl,r) for r in R]); unit=ys.mean()-ys.min()+1e-32
    jobs=[(i,z) for q in json.load(open(fold)) for i,z in zip(q["todo"],q["near"])]; bef=[ys[z[int(d(A[z],A[i]).argmin())]] for i,z in jobs]; O=json.load(open(TMP%(s,n)))
    for k in ARMS:
      g=100*float(np.mean([b-ys[z[int(d(A[z],v(r)).argmin())]] for (i,z),r,b in zip(jobs,O[k],bef)]))/unit; c=[sum(r[a]!=R[i][a] for a in tbl.cols.x) for (i,z),r in zip(jobs,O[k])]
      print("%s\t%s\t%s\t%.3f\t%.2f\t%.1f"%(s,n,k,g,np.mean(c),100*np.median(c)/len(tbl.cols.x)),flush=True)
