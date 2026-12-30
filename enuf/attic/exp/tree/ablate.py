# Ablation of y.py: each arm is y.py's own source, with one edit. Design data
# only (252 problems, 10 folds), never the holdout.
# Run: pypy3 -B ablate.py > ablate.tsv; then: python3 ablate.py sum
import sys,os,json,time,types; ARG=sys.argv[1:]; sys.argv=["x"]; sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__)); SRC=open(D+"/../../../y.py").read()
opt=lambda k,v:lambda s:(s,{k:v})
def sub(a,b):
  def f(s): assert s.count(a)==1,(s.count(a),a); return s.replace(a,b),{}
  return f
ARMS={ # name: (tasks, edit)
 "base":("rco",lambda s:(s,{})),
 "no doubt about small leaves":("rc",opt("doubt",0)),
 "all effects":("rco",opt("top",10**6)),
 "top 1":("rco",sub("most = max(the.top, ceil(len(tree.tbl.x) / the.part))","most = 1")),
 "top 3":("rco",sub("most = max(the.top, ceil(len(tree.tbl.x) / the.part))","most = 3")),
 "top 5":("rco",opt("part",10**6)),
 "3 bins":("rco",opt("bins",3)),"5 bins":("rco",opt("bins",5)),"16 bins":("rco",opt("bins",16)),
 "leaf 1":("rco",opt("leaf",1)),"leaf 10":("rco",opt("leaf",10)),
 "tree steps only":("c",sub("for b in held: e[b[0]] = e.get(b[0], 0) + points[k][b]","e = {at: 2*v for at,v in e.items()}")),
 "points only":("c",sub("e = {at: v/2 for at,v in steps(tree, row, k).items()}","e = {}")),
 "full steps, not half":("c",sub("e = {at: v/2 for","e = {at: v for")),
 "quarter steps":("c",sub("e = {at: v/2 for","e = {at: v/4 for")),
 "points on winning cuts only":("c",sub("for _,(at,lo,hi) in t.seen.values():","for at,lo,hi in ([t.bin] if t.bin else []):")),
 "points on root cuts only":("c",sub("  for t in nodes(tree):\n    for _,(at","  for t in [tree]:\n    for _,(at")),
 "one pass, not five":("c",opt("rounds",1)),
 "20 passes":("c",opt("rounds",20)),
 "no doubt about small bins":("c",opt("few",0)),
 "no snapping":("o",sub("{at: snap(tbl, at, best.tbl.cols[at].mid())","{at: best.tbl.cols[at].mid()")),
 "ignore gains":("o",sub("return {at: g * (1 if","return {at: (1 if")),
 "ignore distances":("o",sub("tree.tbl.cols[at].gap(row[at], want[at]))","(row[at] != want[at]))")),
 "only columns the tree split on":("o",sub("for at in tree.seen if best.tbl.cols[at].n}","for at in {t.bin[0] for t in nodes(tree) if t.bin} & set(tree.seen)\n          if best.tbl.cols[at].n}")),
 "no tree: aim at the best 7 rows":("o",sub("  while best.bin:\n    best = min(best.yes, best.no, key=lambda t: t.here.mu)\n","  best = o(tbl=Tbl([tbl.names, *sorted(tbl.rows, key=y)[:7]]))\n")),
}
def arm(k):
  s,o=ARMS[k][1](SRC); m=types.ModuleType("y_"+k); exec(compile(s,k,"exec"),m.__dict__); vars(m.the).update(o); return m
def load():
  global E,auc,M
  sys.path[:0]=[D+"/../frozen",D+"/../../.."]; import enuf as E; from enuf_eg import auc; M={k:arm(k) for k in ARMS}
def pred(f):
  L=open(D+"/../one/folds4k/"+f).read().split("\n"); task,file,at=L[0],L[1],int(L[2])-1; tbl=E.read(file); cls=task=="classify"; memo={}
  def dy(r):
    if r not in memo: memo[r]=E.disty(tbl,r)
    return memo[r]
  y=(lambda r:r[at]) if cls or at>=0 else dy; pick=lambda s:[tuple(tbl.rows[int(i)-1]) for i in s.split()]
  for k,m in M.items():
    if task[0] not in ARMS[k][0]: continue
    S=[]; t=time.time()
    for l in [l for l in L[3:] if l.strip()]:
      _,tr,te=l.split("\t"); tr,te=pick(tr),pick(te); g=(m.classify if cls else m.regress)(m.Tbl([tbl.names,*tr]),y); got=[g(r) for r in te]
      if cls: S+=[100*E.mean(auc([(q.get(c,0),y(r)==c) for q,r in zip(got,te)]) for c in {y(r) for r in te})]
      else: mu=E.mean(map(y,tr)); S+=[100*(1-sum(abs(a-y(r)) for a,r in zip(got,te))/(sum(abs(mu-y(r)) for r in te)+1e-32))]
    yield task,file.split("moot/")[1],k,E.mean(S),time.time()-t,0
def plan(f):
  file=open(D+"/../plan/in/"+f.replace(".json",".txt")).readline().strip(); tbl=E.read(file); R=[tuple(r) for r in tbl.rows]
  ys=[E.disty(tbl,r) for r in R]; unit=E.mean(ys)-min(ys)+1e-32; dist=lambda a,b:sum(E.gap(tbl.cols[c],a[c],b[c])**2 for c in tbl.x); F=json.load(open(D+"/../plan/in/"+f)); near={}
  def y1(n,i,z,r): return ys[min(z,key=lambda j:dist(R[j],r))]
  before=[[y1(n,i,z,R[i]) for i,z in zip(q["todo"],q["near"])] for n,q in enumerate(F)]
  for k,m in M.items():
    if "o" not in ARMS[k][0]: continue
    S=[]; C=[]; t=0
    for n,q in enumerate(F):
      t0=time.time(); w=m.Tbl([tbl.names,*[R[i] for i in q["train"][:50]]]); p=m.optimize(w,m.yfun(w)); new=[p(R[i]) for i in q["todo"]]; t+=time.time()-t0
      for i,z,b,r in zip(q["todo"],q["near"],before[n],new): S+=[100*(b-y1(n,i,z,r))/unit]; C+=[sum(r[c]!=R[i][c] for c in tbl.x)]
    yield "optimize",file.split("moot/")[1],k,E.mean(S),t,E.mean(C)
def go(j):
  try: return "\n".join("%s\t%s\t%s\t%.3f\t%.3f\t%.2f"%r for r in (plan if j.endswith(".json") else pred)(j))
  except Exception: import traceback; return "ERR\t%s\t%s"%(j,traceback.format_exc()[-400:].replace("\n"," | "))
if ARG==["sum"]:
  from statistics import mean,median; d={}
  for l in open(D+"/ablate.tsv"):
    w=l.rstrip("\n").split("\t")
    if w[0]=="ERR": print(l[:500]); continue
    d.setdefault(w[0],{}).setdefault(w[1],{})[w[2]]=tuple(map(float,w[3:]))
  for t,fs in d.items():
    print("\n%s, %d sets"%(t,len(fs))); print("  %-34s %5s %6s %5s  better/same/worse by 1 | changes"%("","mean","vs","+-"))
    for k in ARMS:
      if k not in next(iter(fs.values())): continue
      q=[v[k][0]-v["base"][0] for v in fs.values()]; m=mean(q); se=(sum((x-m)**2 for x in q)/(len(q)-1)/len(q))**.5
      print("  %-34s %5.1f %+6.2f %5.2f %s %3d/%3d/%3d | %.1f"%(k,mean(v[k][0] for v in fs.values()),m,se,"**" if abs(m)>2*se and abs(m)>.5 else "  ",sum(x>1 for x in q),sum(abs(x)<=1 for x in q),sum(x<-1 for x in q),mean(v[k][2] for v in fs.values())))
elif __name__=="__main__":
  from multiprocessing import get_context
  load(); J=[f for f in os.listdir(D+"/../plan/in") if f.endswith(".json")]+open(D+"/../one/todo.txt").read().split()
  J.sort(key=lambda j:-os.path.getsize(D+("/../plan/in/" if j.endswith(".json") else "/../one/folds4k/")+j))
  with get_context("fork").Pool(7) as P:
    for s in P.imap_unordered(go,J): print(s,flush=True)
