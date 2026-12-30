# y.py's three back ends vs the frozen enuf.py, on the design data (Table 1).
# Same folds as the paper (all 10). The holdout is not used.
# Run: pypy3 -B three.py > three.tsv; then: python3 three.py sum
import sys,os,json,time,random; sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__)); FOLDS=10
def load():
  global T,E,auc
  sys.path[:0]=[D+"/../../.."]; import y as T
  sys.path[:0]=[D+"/../frozen"]; import enuf as E
  assert "frozen" in E.__file__
  from enuf_eg import auc
def ymk(names,rows): return T.Tbl([names,*map(tuple,rows)])
def points_only(tbl,y,leaf=3):
  w=T.steps; T.steps=lambda *a:{}
  try: g=T.classify(tbl,y)
  finally: T.steps=w
  def f(r):
    w=T.steps; T.steps=lambda *a:{}
    try: return g(r)
    finally: T.steps=w
  return f
def leafy(n):
  def f(tbl,y):
    T.the.leaf=n
    try: return T.classify(tbl,y)
    finally: T.the.leaf=3
  return f
def pred(f):
  L=open(D+"/../one/folds4k/"+f).read().split("\n"); task,file,at=L[0],L[1],int(L[2])-1
  tbl=E.read(file); cls=task=="classify"; memo={}; out={}; pick=lambda s:[tuple(tbl.rows[int(i)-1]) for i in s.split()]
  def dy(r):
    if r not in memo: memo[r]=E.disty(tbl,r)
    return memo[r]
  y=(lambda r:r[at]) if cls or at>=0 else dy; F=[l for l in L[3:] if l.strip()][:FOLDS]
  ARMS={"frozen":lambda a,y:(E.classify if cls else E.regress)(E.Tbl(tbl.names,a),y)}
  if cls: ARMS.update({"y":lambda a,y:T.classify(ymk(tbl.names,a),y),"y leaf10":lambda a,y:leafy(10)(ymk(tbl.names,a),y),"y points only":lambda a,y:points_only(ymk(tbl.names,a),y)})
  else: ARMS["y"]=lambda a,y:T.regress(ymk(tbl.names,a),y)
  for k,arm in ARMS.items():
    s=0; t=time.time()
    for l in F:
      _,tr,te=l.split("\t"); tr,te=pick(tr),pick(te); g=arm(tr,y); got=[g(r) for r in te]
      if cls: s+=100*E.mean(auc([(q.get(c,0),y(r)==c) for q,r in zip(got,te)]) for c in {y(r) for r in te})
      else: mu=E.mean(map(y,tr)); s+=100*(1-sum(abs(a-y(r)) for a,r in zip(got,te))/(sum(abs(mu-y(r)) for r in te)+1e-32))
    out[k]=(s/len(F),(time.time()-t)/len(F),0)
  return task,file.split("moot/")[1],out
def plan(f):
  file=open(D+"/../plan/in/"+f.replace(".json",".txt")).readline().strip(); tbl=E.read(file); R=[tuple(r) for r in tbl.rows]
  ys=[E.disty(tbl,r) for r in R]; unit=E.mean(ys)-min(ys)+1e-32; out={}; dist=lambda a,b:sum(E.gap(tbl.cols[c],a[c],b[c])**2 for c in tbl.x)
  def fz(rows): t=E.planner(tbl.names,rows); return lambda r:E.plan(t,list(r))
  def yy(rows): t=ymk(tbl.names,rows); return T.optimize(t,T.yfun(t))
  F=json.load(open(D+"/../plan/in/"+f)); sc={"frozen":[],"y":[]}; ch={"frozen":[],"y":[]}; tm=dict(frozen=0,y=0)
  for q in F:
    for k,arm in(("frozen",fz),("y",yy)):
      t=time.time(); p=arm([R[i] for i in q["train"][:50]]); new=[p(R[i]) for i in q["todo"]]; tm[k]+=time.time()-t
      for i,z,n in zip(q["todo"],q["near"],new):
        y1=lambda r:ys[min(z,key=lambda j:dist(R[j],r))]
        sc[k].append(100*(y1(R[i])-y1(n))/unit); ch[k].append(sum(n[c]!=R[i][c] for c in tbl.x))
  for k in sc: out[k]=(E.mean(sc[k]),tm[k]/len(F),E.mean(ch[k]))
  return "optimize",file.split("moot/")[1],out
def go(j):
  try: r=(plan if j.endswith(".json") else pred)(j)
  except Exception as e: import traceback; return "ERR\t%s\t%s"%(j,traceback.format_exc()[-300:].replace("\n"," | "))
  return "\n".join("%s\t%s\t%s\t%.3f\t%.4f\t%.2f"%(r[0],r[1],k,*v) for k,v in r[2].items())
if sys.argv[1:]==["sum"]:
  from statistics import mean,median
  sys.path[:0]=[D+"/../one"]; d={}
  for l in open(D+"/three.tsv"):
    w=l.rstrip("\n").split("\t")
    if w[0]=="ERR": print(l[:300]); continue
    d.setdefault(w[0],{}).setdefault(w[1],{})[w[2]]=tuple(map(float,w[3:]))
  for task,fs in d.items():
    print(task,len(fs),"sets")
    for k in next(iter(fs.values())):
      q=[v[k][0]-v["frozen"][0] for v in fs.values()]; se=(sum((x-mean(q))**2 for x in q)/(len(q)-1)/len(q))**.5
      print("  %-14s mean %5.1f | vs frozen %+5.1f +- %.1f, median %+.1f; better/same/worse by 1: %d/%d/%d | secs %.2f (max %.1f) | changes %.1f"%(k,mean(v[k][0] for v in fs.values()),mean(q),se,median(q),sum(x>1 for x in q),sum(abs(x)<=1 for x in q),sum(x<-1 for x in q),median(v[k][1] for v in fs.values()),max(v[k][1] for v in fs.values()),mean(v[k][2] for v in fs.values())))
else:
  from multiprocessing import get_context
  load(); J=[f for f in os.listdir(D+"/../plan/in") if f.endswith(".json")]+open(D+"/../one/todo.txt").read().split()
  random.seed(1); random.shuffle(J)
  with get_context("fork").Pool(7) as P:
    for s in P.imap_unordered(go,J): print(s,flush=True)
