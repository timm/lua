# How many attributes does enuf.py use, and what if weak ones are ignored?
# A column is weak if its effect < eps * the largest: for regress, effect =
# pull at the root; for classify, a class's largest |points| in the column.
# Usage: pypy3 attrs.py folds4k/FILE   (task,file,eps,score,x,model,row)
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf/attic")); import enuf_cut as T; from stats import auc
the=T.the; mean=T.mean
def points(tbl,y):
  "as enuf.Points, but returns the parts"
  mu=mean(y(r) for r in tbl.rows); err=[y(r)-mu for r in tbl.rows]; pts={b:0 for b in T.xbins(tbl)}
  ins={b:[i for i,r in enumerate(tbl.rows) if T.has(b,r)] for b in pts}
  for _ in range(the.rounds):
    for b,rows in ins.items():
      d=sum(err[i] for i in rows)/(len(rows)+the.few); pts[b]+=the.rate*d
      for i in rows: err[i]-=the.rate*d
  return mu,pts
def attrs(t): return {t.bin[0]}|attrs(t.yes)|attrs(t.no) if t.bin else set()
def path(t,r):
  s=set()
  while t.bin: s.add(t.bin[0]); t=t.yes if T.has(t.bin,r) else t.no
  return len(s)
L=open(sys.argv[1]).read().split("\n"); task,file,at=L[0],L[1],int(L[2])-1
tbl=T.read(file); cls=task=="classify"; memo={}; pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]
def dy(r):
  if id(r) not in memo: memo[id(r)]=T.disty(tbl,r)
  return memo[id(r)]
y=(lambda r:r[at]) if cls or at>=0 else dy; out={e:[0]*4 for e in(0,.1,.2)}; n=0
for l in [l for l in L[3:] if l.strip()]:
  _,tr,te=l.split("\t"); tr,te=pick(tr),pick(te); n+=1
  for r in tr: y(r)
  t=T.Tbl(tbl.names,tr)
  if cls: M={k:points(t,lambda r:y(r)==k) for k in {y(r) for r in tr}}
  else: root=T.Tree(t,y); mu=mean(map(y,tr))
  for e,o in out.items():
    if cls:
      keep={}
      for k,(m,pts) in M.items():
        big={}
        for b,p in pts.items(): big[b[0]]=max(big.get(b[0],0),abs(p))
        top=max(big.values()); keep[k]=(m,[(b,p) for b,p in pts.items() if big[b[0]]>=e*top],sum(v>=e*top and v>0 for v in big.values()))
      got=[{k:m+sum(p for b,p in ps if T.has(b,r)) for k,(m,ps,_) in keep.items()} for r in te]
      s=100*mean(auc([(g.get(k,0),y(r)==k) for g,r in zip(got,te)]) for k in {y(r) for r in te})
      a=b=mean(c for _,_,c in keep.values())
    else:
      if e:
        top=max(root.pull.values(),default=0); u=T.Tbl(tbl.names,tr); u.x=[c for c in t.x if root.pull.get(c,0)>=e*top]
        X=T.Tbl.__init__
        def init(it,names,rows=(),X=X,x=u.x): X(it,names,rows); it.x=x
        T.Tbl.__init__=init; tree=T.Tree(u,y); T.Tbl.__init__=X
      else: tree=root
      s=100*(1-sum(abs(T.smooth(tree,r)-y(r)) for r in te)/(sum(abs(mu-y(r)) for r in te)+1e-32))
      a=len(attrs(tree)); b=mean(path(tree,r) for r in te)
    for i,v in enumerate((s,len(t.x),a,b)): o[i]+=v
for e,o in out.items(): print(task,file.split("moot/")[1],e,*["%.4f"%(v/n) for v in o],sep="\t")
