# Score ENUF, TabICL, LightGBM on new data. Protocol of the design runs.
#   run.py LIST split|enuf|tabicl|lgbm|judge     LIST = pilot (or list)
# split, tabicl, lgbm, judge need ~/.venvs/tabicl/bin/python; enuf: pypy3.
# Prediction: 10 folds; at most 4000 train, 1000 test rows. Planning: 10
# folds, 50 labels, 100 rows to improve, at most max(5,|x|/3) changes each.
import sys,os,json,time,hashlib,math
LIST,WHAT=sys.argv[1],sys.argv[2]; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.dont_write_bytecode=True; OUT=f"run_{LIST}/"; os.makedirs(OUT,exist_ok=True)
FROZEN="../frozen/enuf.py"; assert hashlib.sha256(open("../../../enuf.py","rb").read()).hexdigest()==open("../frozen/SHA256").read().split()[0]==hashlib.sha256(open(FROZEN,"rb").read()).hexdigest(),"enuf.py is not the frozen one"
TODO=[l.split("\t")[:3] for l in open(os.getenv("TSV") or f"final/{LIST}.tsv").read().strip().split("\n")[1:]]
path=lambda t,n:os.path.expanduser(n) if "/" in n else os.path.abspath(f"final/{t}/{n}.csv")
base=lambda n:os.path.basename(n).replace(".csv","")
def dev(): sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev"))
if WHAT=="split":
  sys.argv=sys.argv[:1]; dev(); sys.path.insert(0,"../plan"); import mk; from data import Tbl; from lib import csv,xval
  for t,k,n in TODO:
    f=path(t,n)
    if t=="opt":
      os.makedirs(OUT+"in",exist_ok=True); mk.S=OUT; mk.P[base(n)]=f; mk.mk(base(n))
      F=json.load(open(OUT+f"in/{base(n)}.json"))
      for q in F: q["rnd"]=q["train"][:50]
      json.dump(F,open(OUT+f"in/{base(n)}.json","w")); continue
    tbl=Tbl(csv(f)); at=tbl.cols.klass
    if at is None: at=next(iter(tbl.cols.y))
    pos={id(r):i for i,r in enumerate(tbl.rows)}; I=lambda rs:[pos[id(r)] for r in rs]
    json.dump([[at,I(tr[:4000]),I(te[:1000])] for tr,te in xval([r for r in tbl.rows if r[at]!="?"],5)],open(OUT+f"{t}.{base(n)}.folds","w"))
    print(t,n,len(tbl.rows),tbl.cols.names[at],flush=True)
elif WHAT=="enuf":
  sys.path.insert(0,"../../.."); import enuf as T; from enuf_eg import auc
  for t,k,n in TODO:
    tbl=T.read(path(t,n)); R=tbl.rows; sec=0; os.makedirs(OUT+"plans",exist_ok=True)
    if t=="opt":
      P=[]
      for q in json.load(open(OUT+f"in/{base(n)}.json")):
        t0=time.time(); tree=T.planner(tbl.names,[R[i] for i in q["rnd"]]); P+=[T.plan(tree,R[i]) for i in q["todo"]]; sec+=time.time()-t0
      json.dump([sec,P],open(OUT+f"plans/{base(n)}.enuf","w")); continue
    x=[]
    for at,tr,te in json.load(open(OUT+f"{t}.{base(n)}.folds")):
      tr,te=[R[i] for i in tr],[R[i] for i in te]; y=lambda r:r[at]
      if t=="cls" and len({y(r) for r in tr})<2: continue
      t0=time.time(); g=(T.classify if t=="cls" else T.regress)(T.Tbl(tbl.names,tr),y); got=[g(r) for r in te]; sec+=time.time()-t0
      if t=="cls": x+=[100*T.mean(auc([(s.get(c,0),y(r)==c) for s,r in zip(got,te)]) for c in {y(r) for r in te})]
      else: mu=T.mean(map(y,tr)); x+=[100*(1-sum(abs(a-y(r)) for a,r in zip(got,te))/(sum(abs(mu-y(r)) for r in te)+1e-32))]
    print(json.dumps([t,k,base(n),"ENUF",sum(x)/len(x),sec/len(x)]),flush=True)
elif WHAT in("tabicl","lgbm"):
  who=WHAT; sys.argv=["nn2",who,"cls"]; dev(); sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev/etc/exp")); os.environ.setdefault("NN_DEVICE","cpu"); import nn2,numpy as np
  from data import Tbl,Sym,disty; from lib import csv
  sys.path.insert(0,"../../.."); import importlib.util as iu
  s=iu.spec_from_file_location("frozen_enuf",FROZEN); T=iu.module_from_spec(s); s.loader.exec_module(T)
  for t,k,n in TODO:
    if t!="opt":
      nn2.random.seed(1); r=nn2.go(path(t,n),t=="cls",who); print(json.dumps([t,k,base(n),who,r.get(who),r.get("secs",0)/10,r.get("SKIP")]),flush=True); continue
    # plan: guess d2h from 50 labels; try moves to the best centroid and 7 best labels
    tbl=T.read(path(t,n)); R=tbl.rows; K=max(5,math.ceil(len(tbl.x)/3)); sec=0; P=[]
    for q in json.load(open(OUT+f"in/{base(n)}.json")):
      t0=time.time(); lab=T.Tbl(tbl.names,[R[i] for i in q["rnd"]]); L=sorted(lab.rows,key=lambda r:T.disty(lab,r)); code={}
      def enc(r): return [ (tbl.cols[a].mu if tbl.names[a][0].isupper() else -1) if r[a]=="?" else r[a] if tbl.names[a][0].isupper() else code.setdefault((a,r[a]),len(code)) for a in tbl.x]
      b=T.Tbl(tbl.names,L[:int(len(L)**.5)]); goals=[[c.mid() if c.n else "?" for c in b.cols]]+L[:7]
      m=nn2.arm(who,False); m.fit(np.array([enc(r) for r in lab.rows],float),np.array([T.disty(lab,r) for r in lab.rows],float))
      def toward(r,g):
        z=sorted((a for a in tbl.x if g[a]!="?"),key=lambda a:-T.gap(tbl.cols[a],r[a],g[a]))[:K]; new=r[:]
        for a in z: new[a]=g[a]
        return new
      C=[[toward(R[i],g) for g in goals] for i in q["todo"]]; ys=m.predict(np.array([enc(c) for cs in C for c in cs],float)).reshape(len(C),-1)
      P+=[cs[int(j)] for cs,j in zip(C,ys.argmin(1))]; sec+=time.time()-t0
    json.dump([sec,P],open(OUT+f"plans/{base(n)}.{who}","w")); print("planned",n,who,round(sec,1),flush=True)
elif WHAT=="judge":
  sys.argv=sys.argv[:1]; dev(); sys.path.insert(0,"../plan"); import mk,numpy as np; from data import Tbl,disty; from lib import csv
  for t,k,n in TODO:
    if t!="opt": continue
    tbl=Tbl(csv(path(t,n))); R=tbl.rows; v,d=mk.enc(tbl); A=np.array([v(r) for r in R]); ys=np.array([disty(tbl,r) for r in R]); unit=ys.mean()-ys.min()+1e-32
    jobs=[(i,z) for q in json.load(open(OUT+f"in/{base(n)}.json")) for i,z in zip(q["todo"],q["near"])]; bef=[ys[z[int(d(A[z],A[i]).argmin())]] for i,z in jobs]
    for who in("enuf","tabicl","lgbm"):
      sec,P=json.load(open(OUT+f"plans/{base(n)}.{who}")); assert len(P)==len(jobs)
      g=100*float(np.mean([b-ys[z[int(d(A[z],v(r)).argmin())]] for (i,z),r,b in zip(jobs,P,bef)]))/unit
      print(json.dumps([t,k,base(n),"ENUF" if who=="enuf" else who,g,sec,float(np.mean([sum(r[c]!=R[i][c] for c in tbl.cols.x) for (i,z),r in zip(jobs,P)]))]),flush=True)
