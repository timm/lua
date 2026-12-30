# Score the frozen y.py on the 104 holdout problems: same rows, same judge as
# run.py. pypy3 -B run_y.py > run_y.log; then, for the plans' scores:
# ~/.venvs/tabicl/bin/python -B run_y.py judge >> run_y.log
import sys,os,json,time,hashlib; sys.dont_write_bytecode=True
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); OUT="run_list/"; JUDGE=sys.argv[1:]==["judge"]; sys.argv=sys.argv[:1]
TODO=[l.split("\t")[:3] for l in open("final/list.tsv").read().strip().split("\n")[1:]]
path=lambda t,n:os.path.abspath(f"final/{t}/{n}.csv")
def y(j):
  t,k,n=j
  try:
    names,*R=T.csv(path(t,n))
    if t=="opt":
      P=[]; sec=0
      for q in json.load(open(OUT+f"in/{n}.json")):
        t0=time.time(); w=T.Tbl([names,*[R[i] for i in q["rnd"]]]); p=T.optimize(w,T.yfun(w)); P+=[p(R[i]) for i in q["todo"]]; sec+=time.time()-t0
      with open(OUT+f"plans/{n}.y","w") as fp: json.dump([sec,P],fp)
      return None
    x=[]; sec=0
    for at,tr,te in json.load(open(OUT+f"{t}.{n}.folds")):
      tr,te=[R[i] for i in tr],[R[i] for i in te]; y=lambda r:r[at]
      if t=="cls" and len({y(r) for r in tr})<2: continue
      t0=time.time(); g=(T.classify if t=="cls" else T.regress)(T.Tbl([names,*tr]),y); got=[g(r) for r in te]; sec+=time.time()-t0
      if t=="cls": x+=[100*E.mean(auc([(s.get(c,0),y(r)==c) for s,r in zip(got,te)]) for c in {y(r) for r in te})]
      else: mu=E.mean(map(y,tr)); x+=[100*(1-sum(abs(a-y(r)) for a,r in zip(got,te))/(sum(abs(mu-y(r)) for r in te)+1e-32))]
    return json.dumps([t,k,n,"y",sum(x)/len(x),sec/len(x)])
  except Exception: import traceback; return "ERR %s %s"%(j,traceback.format_exc()[-400:].replace("\n"," | "))
if __name__=="__main__" and not JUDGE:
  assert hashlib.sha256(open("../frozen2/y.py","rb").read()).hexdigest()==open("../frozen2/SHA256").read().split()[0]
  sys.path[:0]=["../frozen2","../../.."]; import y as T, enuf as E; from enuf_eg import auc
  assert "frozen2" in T.__file__
  y_=y
  from multiprocessing import get_context
  with get_context("fork").Pool(7) as P:
    for s in P.imap_unordered(y_,TODO,1):
      if s: print(s,flush=True)
elif __name__=="__main__":
  sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev")); sys.path.insert(0,"../plan"); import mk,numpy as np; from data import Tbl,disty; from lib import csv
  for t,k,n in TODO:
    if t!="opt": continue
    tbl=Tbl(csv(path(t,n))); R=tbl.rows; v,d=mk.enc(tbl); A=np.array([v(r) for r in R]); ys=np.array([disty(tbl,r) for r in R]); unit=ys.mean()-ys.min()+1e-32
    jobs=[(i,z) for q in json.load(open(OUT+f"in/{n}.json")) for i,z in zip(q["todo"],q["near"])]; bef=[ys[z[int(d(A[z],A[i]).argmin())]] for i,z in jobs]
    for who in("enuf","y"):    # enuf again, to check that this judge repeats its old scores
      sec,P=json.load(open(OUT+f"plans/{n}.{who}")); assert len(P)==len(jobs)
      g=100*float(np.mean([b-ys[z[int(d(A[z],v(r)).argmin())]] for (i,z),r,b in zip(jobs,P,bef)]))/unit
      print(json.dumps([t,k,n,"y" if who=="y" else "check",g,sec,float(np.mean([sum(r[c]!=R[i][c] for c in tbl.cols.x) for (i,z),r in zip(jobs,P)]))]),flush=True)
