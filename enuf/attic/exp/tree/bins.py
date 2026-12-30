# Experiment: where Points gets its bins: xbins, one tree, or one tree per column.
# Run: pypy3 bins.py (needs ~/gits/moot). ytree.py is a frozen y.py.
import sys,os,glob,random,time; sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+"/../../.."]
import ytree as T, enuf as E
from statistics import mean,median
from multiprocessing import Pool
def points(tbl,y,bins):
  keep=E.xbins; E.xbins=lambda t:iter(bins)
  try: return E.Points(tbl,y)
  finally: E.xbins=keep
def cuts(t,d):
  if t.bin:
    at,lo,hi=t.bin; d.setdefault(at,set()).add((lo==hi,hi)); cuts(t.yes,d); cuts(t.no,d)
  return d
def bins(d):
  for at,s in d.items():
    ns=sorted(v for sym,v in s if not sym); 
    for v in (v for sym,v in s if sym): yield at,v,v
    if ns:
      e=[-T.BIG,*ns,T.BIG]
      for lo,hi in zip(e,e[1:]): yield at,lo,hi
def one(tbl,y,of,leaf):            # bins from one tree over all columns
  T.the.leaf=leaf; return list(bins(cuts(T.Tree(T.Tbl([tbl.names,*tbl.rows]),y,of),{})))
def percol(tbl,y,of,leaf):         # bins from one tiny tree per column
  T.the.leaf=max(leaf,len(tbl.rows)//16); d={}
  for at in tbl.x:
    s=tbl.names[at]; s=("A" if s[0].isupper() else "a")
    t=T.Tbl([(s,"z!"),*[(r[at],y(r)) for r in tbl.rows]])
    for a,v in cuts(T.Tree(t,lambda r:r[1],of),{}).items(): d[at]=v
  return list(bins(d))
def job(a):
  kind,f,seed=a; random.seed(seed); out={}; tm={}
  try:
    tbl=E.read(f); at=E.klass(tbl); R=[r for r in tbl.rows if r[at]!="?"]
    if len(R)<60 or len(tbl.x)>40: return
    R=random.sample(R,min(400,len(R))); h=len(R)//2; tr=E.Tbl(tbl.names,R[:h]); te=R[h:]; y=lambda r:r[at]
    reg=kind=="regression"; of=T.Num if reg else T.Sym; lf=3 if reg else 10
    if not reg and len({y(r) for r in R})>8: return
    if reg: tree=E.Tree(tr,y,E.Num,3)
    else:   tree=E.Tree(tr,y,E.Sym,10)
    B={"now":lambda:list(E.xbins(tr)),"onetree":lambda:one(tr,y,of,lf),"percol":lambda:percol(tr,y,of,lf),"treeonly":None}
    for k,b in B.items():
      t0=time.time(); nb=0
      if reg:
        if b:
          bs=b(); nb=len(bs); p=points(tr,y,bs); e=E.Tree(tr,lambda r:y(r)-p(r),E.Num,3); g=lambda r:p(r)+E.smooth(e,r,E.Num.mid)
        else: g=lambda r:E.smooth(tree,r,E.Num.mid)
        mu=mean(map(y,tr.rows)); den=mean(abs(mu-y(r)) for r in te)
        if not den: return
        s=100*(1-mean(abs(g(r)-y(r)) for r in te)/den)
      else:
        ks=list(tree.here.has); vote=lambda r,c:E.smooth(tree,r,lambda q:q.has.get(c,0)/q.n)
        if b:
          bs=b(); nb=len(bs); p={c:points(tr,lambda r:y(r)==c,bs) for c in ks}
          g=lambda r,c:p[c](r)+vote(r,c)/2
        else: g=vote
        A=[E.auc([(g(r,c),y(r)==c) for r in te]) for c in ks if 0<sum(y(r)==c for r in te)<len(te)]
        if not A: return
        s=100*mean(A)
      out[k]=s; tm[k]=(time.time()-t0,nb,len(tr.x))
    return kind,f,out,tm
  except Exception as e: return kind,f,repr(e)[:80],None
if __name__=="__main__":
  M=os.path.expanduser("~/gits/moot/"); J=[(k,f,s) for k in("regression","classify") for f in sorted(glob.glob(M+k+"/*.csv")) if os.path.getsize(f)<1.5e6 for s in(1,2,3)]
  with Pool(6) as P: Z=[z for z in P.imap_unordered(job,J) if z]
  bad=[z for z in Z if z[3] is None]; print("errors",len(bad),{b[2] for b in bad})
  for kind in("regression","classify"):
    d={}
    for z in Z:
      if z[0]==kind and z[3]: d.setdefault(z[1],[]).append((z[2],z[3]))
    print(kind,len(d),"sets", "(MAE improvement on mean, %)" if kind[0]=="r" else "(AUC)")
    m={k:[mean(o[k] for o,_ in v) for v in d.values()] for k in("now","onetree","percol","treeonly")}
    for k,v in m.items():
      df=[a-b for a,b in zip(v,m["now"])]
      sd=(sum((x-mean(df))**2 for x in df)/max(1,len(df)-1)/len(df))**.5
      T_=[t[k] for v2 in d.values() for _,t in v2]
      print("  %-9s mean %5.1f median %5.1f | vs now %+.1f +- %.1f  better/same/worse by 1: %d/%d/%d | bins %d secs %.2f"%(k,mean(v),median(v),mean(df),sd,sum(x>1 for x in df),sum(abs(x)<=1 for x in df),sum(x<-1 for x in df),mean(t[1] for t in T_),mean(t[0] for t in T_)))
