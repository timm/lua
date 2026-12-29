import glob,os,sys,multiprocessing,random
D=os.path.expanduser("~/gh/enuf-dev/"); sys.path.insert(0,D); sys.dont_write_bytecode=True
import classify,regress,optimize,enuf
from classify import perClass
from data import disty,mean,Sym,Tbl
from lib import csv,xval
from stats import auc
M=os.path.expanduser("~/gits/moot/")
def go(a):
  task,file=a
  try:
    tbl=Tbl(csv(file)); at=tbl.cols.klass; pos={id(r):i+1 for i,r in enumerate(tbl.rows)}; L=[]
    if task=="regress":
      if at is None and len(tbl.cols.y)==1: at=next(iter(tbl.cols.y))
      multi=at is None and len(tbl.cols.y)>1
      if not multi and (at is None or type(tbl.cols.all[at]) is Sym): return
      y=(lambda r:disty(tbl,r)) if multi else (lambda r:r[at])
    elif task=="classify":
      if at is None: return
      y=lambda r:r[at]
    else:
      if not tbl.cols.y: return
      y=lambda r:0; w=enuf.win(tbl)
    for train,test in xval([r for r in tbl.rows if y(r)!="?"],5):
      test=test[:1000]
      if task=="regress":
        rows=train[:4000]; f=regress.rules(tbl,y,rows); mu=mean(map(y,rows))
        s=100*(1-mean(abs(f(r)-y(r)) for r in test)/(mean(abs(mu-y(r)) for r in test)+1e-32))
      elif task=="classify":
        rows=train[:4000]
        if len({y(r) for r in rows})<2 or not test: continue
        f=classify.rules(tbl,rows,y); got=[(f(r),y(r)) for r in test]
        s=100*mean(auc([(v.get(c,-1e9),k==c) for v,k in got]) for c in {k for _,k in got})
      else:
        rows=train[:45]
        _,b=enuf.validate(tbl,train,test,lambda lab:optimize.rules(tbl,lab),lambda g,r:g(r))
        s=w(b)
      L.append("%.4f\t%s\t%s"%(s," ".join(str(pos[id(r)]) for r in rows)," ".join(str(pos[id(r)]) for r in test)))
    if L:
      with open("folds4k/%s@%s"%(task,file[len(M):].replace("/","@")),"w") as fp: fp.write("\n".join([task,file,str(at+1 if at is not None else 0)]+L)+"\n")
  except Exception as e: print("ERR",task,file,repr(e)[:100],flush=True)
if __name__=="__main__":
  jobs=[("regress",f) for f in glob.glob(M+"regression/*.csv")+glob.glob(M+"optimize/config/*.csv")]
  jobs+=[("classify",l.strip()) for l in open(D+"etc/exp/cls_sets.txt") if l.strip()]
  jobs.sort(key=lambda j:-os.path.getsize(j[1]))
  with multiprocessing.get_context("fork").Pool(7) as p:
    for _ in p.imap_unordered(go,jobs,chunksize=1): pass
