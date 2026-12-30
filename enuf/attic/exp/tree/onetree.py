# Experiment: regression with one tree or two.
# Run: pypy3 onetree.py (needs ~/gits/moot). ytree.py is a frozen y.py.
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
def grow(tbl,rows,y,of,leaf,d):     # like y.py Tree, but d keeps every column's best cut
  ys=[y(r) for r in rows]; here=T.adds(ys,of()); t=E.o(here=here,bin=None); most=1e-12
  for at in tbl.x:
    xys=[(r[at],v) for r,v in zip(rows,ys) if r[at]!="?"]
    if not xys: continue
    all=T.adds((v for _,v in xys),of()); top,cut=1e-12,None
    for yes,lo,hi in tbl.cols[at].cut(xys,of):
      if min(yes.n,all.n-yes.n)>=leaf:
        g=all.spread()-yes.spread()-(all-yes).spread()
        if g>top: top,cut=g,(at,lo,hi)
    if cut:
      d.setdefault(at,set()).add((cut[1]==cut[2],cut[2]))
      if top>most: most,t.bin=top,cut
  if t.bin:
    a,b=[],[]
    for r in rows: (a if T.has(t.bin,r) else b).append(r)
    t.yes=grow(tbl,a,y,of,leaf,d); t.no=grow(tbl,b,y,of,leaf,d)
  return t
def job(a):
  kind,f,seed=a; random.seed(seed); out={}; tm={}
  try:
    tbl=E.read(f); at=E.klass(tbl); R=[r for r in tbl.rows if r[at]!="?"]
    if len(R)<60 or len(tbl.x)>40: return
    R=random.sample(R,min(400,len(R))); h=len(R)//2; tr=E.Tbl(tbl.names,R[:h]); te=R[h:]; y=lambda r:r[at]
    mu=mean(map(y,tr.rows)); den=mean(abs(mu-y(r)) for r in te)
    if not den: return
    mid=lambda q:q.mu; E.the.rounds=5
    p0=points(tr,y,list(E.xbins(tr))); e0=E.Tree(tr,lambda r:y(r)-p0(r),E.Num,3)
    yt=T.Tbl([tbl.names,*tr.rows]); d={}; t1=grow(yt,yt.rows,y,T.Num,3,d); bs=list(bins(d))
    p1=points(tr,y,bs); t2=grow(yt,yt.rows,lambda r:y(r)-p1(r),T.Num,3,{})
    tg=lambda r:E.smooth(t1,r,mid)
    p2=points(tr,lambda r:y(r)-tg(r),bs)
    G={"now":lambda r:p0(r)+E.smooth(e0,r,mid),"two trees":lambda r:p1(r)+E.smooth(t2,r,mid),
       "one: average":lambda r:(p1(r)+tg(r))/2,"one: tree+fix":lambda r:tg(r)+p2(r),
       "tree only":tg,"points only":p1}
    for k in V:
      out[k]=100*(1-mean(abs(G[k](r)-y(r)) for r in te)/den); tm[k]=(0,len(bs),len(tr.x))
    return kind,f,out,tm
  except Exception as e: return kind,f,repr(e)[:80],None
V=("now","two trees","one: average","one: tree+fix","tree only","points only")
if __name__=="__main__":
  M=os.path.expanduser("~/gits/moot/"); J=[(k,f,s) for k in("regression",) for f in sorted(glob.glob(M+k+"/*.csv")) if os.path.getsize(f)<1.5e6 for s in range(21,31)]
  with Pool(6) as P: Z=[z for z in P.imap_unordered(job,J) if z]
  bad=[z for z in Z if z[3] is None]; print("errors",len(bad),{b[2] for b in bad})
  for kind in("regression",):
    d={}
    for z in Z:
      if z[0]==kind and z[3]: d.setdefault(z[1],[]).append((z[2],z[3]))
    print(kind,len(d),"sets", "(MAE improvement on mean, %)" if kind[0]=="r" else "(AUC)")
    m={k:[mean(o[k] for o,_ in v) for v in d.values()] for k in V}
    a,b=m["two trees"],m["one: average"]; q=[x-y for x,y in zip(b,a)]; print("  average - two trees: %+.1f +- %.1f"%(mean(q),(sum((x-mean(q))**2 for x in q)/(len(q)-1)/len(q))**.5))
    for k,v in m.items():
      df=[a-b for a,b in zip(v,m["now"])]
      sd=(sum((x-mean(df))**2 for x in df)/max(1,len(df)-1)/len(df))**.5
      T_=[t[k] for v2 in d.values() for _,t in v2]
      print("  %-15s mean %5.1f median %5.1f | vs now %+.1f +- %.1f  better/same/worse by 1: %d/%d/%d | bins %d secs %.2f"%(k,mean(v),median(v),mean(df),sd,sum(x>1 for x in df),sum(abs(x)<=1 for x in df),sum(x<-1 for x in df),mean(t[1] for t in T_),mean(t[0] for t in T_)))
