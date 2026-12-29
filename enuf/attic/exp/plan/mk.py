import os,sys,json,glob,random,math,multiprocessing
D=os.path.expanduser("~/gh/enuf-dev/"); sys.path.insert(0,D); sys.dont_write_bytecode=True
import numpy as np, optimize, enuf
from data import *; from lib import csv,xval
S=os.path.dirname(os.path.abspath(__file__))+"/"
P={os.path.basename(f):f for f in glob.glob(os.path.expanduser("~/gits/moot/optimize/**/*.csv"),recursive=True)}
def enc(tbl):
  "row -> vector of squashed nums / symbol codes, and the distance"
  xs=tbl.cols.x; isn=np.array([type(tbl.cols.all[a]) is not dict for a in xs]); code={}
  def v(r): return np.array([np.nan if r[a]=="?" else norm(tbl.cols.all[a],r[a]) if n else code.setdefault((a,r[a]),len(code)) for a,n in zip(xs,isn)],float)
  def d(M,x):
    g=np.where(isn,np.abs(M-x),(M!=x)*1.0); g=np.where(isn&np.isnan(M+x),np.where(np.isnan(M)&np.isnan(x),1.0,np.nan),g)
    a=np.where(np.isnan(M),x,M); g=np.where(np.isnan(g),np.maximum(a,1-a),g)
    return (g**2).sum(1)
  return v,d
def mk(f):
  tbl=Tbl(csv(P[f])); R=tbl.rows; pos={id(r):i for i,r in enumerate(R)}; v,d=enc(tbl); folds=[]
  dy=lambda r:disty(tbl,r)
  for train,test in xval(R,5):
    pool=train[:256]; lab=pool[:4]; pool=pool[4:]
    V={id(r):v(r) for r in lab+pool}; lb={}
    while len(lab)<45 and pool:
      lab.sort(key=dy); n=int(len(lab)**.5)
      def mid(rs):
        t=clone(tbl,rs); return v([ (max(c,key=c.get) if c else "?") if type(c) is dict else (c[1] if c[0] else "?") for c in t.cols.all])
      M=np.array([V[id(r)] for r in pool]); s=d(M,mid(lab[:n]))**.5-d(M,mid(lab[n:]))**.5
      lab.append(pool.pop(int(s.argmin())))
    todo=random.sample(test,min(100,len(test)))
    near=[random.sample([x for x in test if x is not r],min(128,len(test)-1)) for r in todo]
    I=lambda rs:[pos[id(r)] for r in rs]
    folds.append(dict(rnd=I(train[:45]),acq=I(lab),train=I(train),todo=I(todo),near=[I(n) for n in near]))
  json.dump(folds,open(S+"in/"+f+".json","w"))
  with open(S+"in/"+f+".txt","w") as fp:
    fp.write(P[f]+"\n")
    for F in folds:
      for a in ("rnd","acq"): fp.write(a+"\t"+" ".join(str(i+1) for i in F[a])+"\t"+" ".join(str(i+1) for i in F["todo"])+"\n")
def judge(f):
  tbl=Tbl(csv(P[f])); R=tbl.rows; v,d=enc(tbl); A=np.array([v(r) for r in R]); ys=np.array([disty(tbl,r) for r in R]); unit=ys.mean()-ys.min()+1e-32
  folds=json.load(open(S+"in/"+f+".json")); arms={}
  for l in open(S+"out/"+f):
    w=l.rstrip("\n").split("\t"); arms.setdefault(w[0],[]).append([optimize_c(x) for x in w[1:]])
  for a in():
    for F in folds:
      tr=clone(tbl,[R[i] for i in F["train"]]); lab=clone(tbl,[R[i] for i in F[a]]); p=optimize.rules(tr,lab).plan
      arms.setdefault(a+".rules",[]).extend(optimize.changes(p,tr,R[i]) for i in F["todo"])
  jobs=[(i,n) for F in folds for i,n in zip(F["todo"],F["near"])]
  before=[ys[n[int(d(A[n],A[i]).argmin())]] for i,n in jobs]; out={"file":f}
  for a,rows in arms.items():
    assert len(rows)==len(jobs),(a,len(rows),len(jobs))
    out[a]=100*float(np.mean([b-ys[n[int(d(A[n],v(r)).argmin())]] for (i,n),r,b in zip(jobs,rows,before)]))/unit
    out[a+"_chg"]=float(np.mean([sum(r[c]!=R[i][c] for c in tbl.cols.x) for (i,n),r in zip(jobs,rows)]))
  return out
from lib import coerce as optimize_c
if __name__=="__main__":
  fs=[json.loads(l)["file"] for l in open(D+"etc/exp/out4k/opt.out") if l[0]=="{"]; fs.sort(key=lambda f:-os.path.getsize(P[f]))
  fn={"mk":mk,"judge":judge}[sys.argv[1]]
  with multiprocessing.get_context("fork").Pool(7) as p:
    for x in p.imap_unordered(fn,fs):
      if x: print(json.dumps(x),flush=True)
