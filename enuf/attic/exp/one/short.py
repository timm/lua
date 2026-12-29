# enuf limited to one fixed list per data set (from enuf.strategy), all folds
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T; from enuf_eg import auc
L=open(sys.argv[1]).read().split("\n")
if "folds4k" in sys.argv[1]:
  task,file,at=L[0],L[1],int(L[2])-1; tbl=T.read(file); cls=task=="classify"; pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]; memo={}; n=tot=0
  def dy(r):
    if id(r) not in memo: memo[id(r)]=T.disty(tbl,r)
    return memo[id(r)]
  y=(lambda r:r[at]) if cls or at>=0 else dy
  for l in [l for l in L[3:] if l.strip()]:
    _,tr,te=l.split("\t"); tr,te=pick(tr),pick(te); n+=1; t=T.Tbl(tbl.names,tr)
    M={k:T.Points(t,lambda r:y(r)==k) for k in set(map(y,tr))} if cls else {0:T.Tree(t,y)}
    W=(lambda k,r:T.weighPoints(*M[k],r)) if cls else (lambda k,r:T.weighTree(M[k],r))
    V={k:T.strategy(t,lambda r:W(k,r)) for k in M}
    def f(k,r): mu,e=W(k,r); return mu+sum(e.get(c,0) for c in V[k])
    if cls: G=[{k:f(k,r) for k in M} for r in te]; tot+=100*T.mean(auc([(g.get(k,0),y(r)==k) for g,r in zip(G,te)]) for k in {y(r) for r in te})
    else: mu=T.mean(map(y,tr)); tot+=100*(1-sum(abs(f(0,r)-y(r)) for r in te)/(sum(abs(mu-y(r)) for r in te)+1e-32))
  print(task,file.split("moot/")[1],"%.4f"%(tot/n),sep="\t")
else:
  tbl=T.read(L[0]); pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]
  for l in L[1:]:
    if l[:4]!="rnd\t": continue
    _,lb,td=l.split("\t"); lb=pick(lb); t=T.planner(tbl.names,lb); V=T.strategy(T.Tbl(tbl.names,lb),lambda r:T.weighPlan(t,r))
    for r in pick(td):
      want,_=T.weighPlan(t,r); q=r[:]
      for c in V: q[c]=want[c]
      print("py",*[repr(float(x)) if type(x) is float else x for x in q],sep="\t")
