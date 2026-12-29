# One explanation for all of enuf.py: a start value, plus a number for each
# attribute. They sum to the prediction, so nothing is approximated.
# Usage: pypy3 why.py eg                  (examples)
#        pypy3 why.py folds4k/FILE        (sizes: task,file,key,value)
#        pypy3 why.py ../plan/in/FILE.txt (ditto, for plans)
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf/attic")); import enuf_cut as T; from stats import auc
the=T.the; mean=T.mean
def Points(tbl,y):
  "enuf.Points, but returning its parts"
  mu=mean(y(r) for r in tbl.rows); err=[y(r)-mu for r in tbl.rows]; pts={b:0 for b in T.xbins(tbl)}
  ins={b:[i for i,r in enumerate(tbl.rows) if T.has(b,r)] for b in pts}
  for _ in range(the.rounds):
    for b,rows in ins.items():
      d=sum(err[i] for i in rows)/(len(rows)+the.few); pts[b]+=the.rate*d
      for i in rows: err[i]-=the.rate*d
  return mu,pts
def whyPoints(m,row):
  mu,pts=m; out={}
  for b,p in pts.items():
    if T.has(b,row): out[b[0]]=out.get(b[0],0)+p
  return mu,out
def whyTree(tree,row):
  mu=v=tree.here.mu; out={}
  while tree.bin:
    at=tree.bin[0]; tree=tree.yes if T.has(tree.bin,row) else tree.no
    d=tree.here.n*(tree.here.mu-v)/(tree.here.n+the.doubt); out[at]=out.get(at,0)+d; v+=d
  return mu,out
big=lambda d:sorted(d.items(),key=lambda kv:-abs(kv[1]))
def total(w,k=None): return w[0]+sum(v for _,v in big(w[1])[:k])
def crowd(ws):
  "attribute -> mean size of its effect, over many rows"
  out={}
  for _,d in ws:
    for at,v in d.items(): out[at]=out.get(at,0)+abs(v)/len(ws)
  return out
def need(d,share=.8):
  "how many top attributes hold this share of the effect?"
  all=sum(map(abs,d.values())); s=n=0
  for _,v in big(d):
    if s>=share*all-1e-12: break
    s+=abs(v); n+=1
  return n
def KS(x):
  "how many attributes to use: fixed, or growing with the number of columns"
  up=lambda v:int(-(-v//1))
  return {"1":1,"2":2,"3":3,"5":5,"7":7,"10":10,"All":None,"Sqrt":up(x**.5),"4th5":max(5,up(x/4)),"3rd5":max(5,up(x/3))}
def steps(t): return 1+min(steps(t.yes),steps(t.no)) if t.bin else 0
def best(t):
  "path to the leaf that plans head for"
  out=[]
  while t.bin: k=min(t.no,t.yes,key=lambda t:t.here.mu); out.append((t.bin,k is t.yes)); t=k
  return out,t
def leaves(t): return leaves(t.yes)+leaves(t.no) if t.bin else 1
if sys.argv[1]=="eg":
  tbl,tr,te=T.half("~/gits/moot/classify/diabetes.csv"); at=T.klass(tbl); t=T.Tbl(tbl.names,tr); ks=sorted({r[at] for r in tr}); k=ks[-1]
  M={k:Points(t,lambda r:r[at]==k) for k in ks}; f=T.classify(t,lambda r:r[at]); W=[whyPoints(M[k],r) for r in te]
  print("CLASSIFY diabetes, classes",ks,"showing",k,"| largest error vs enuf",max(abs(total(w)-f(r)[k]) for w,r in zip(W,te)),"| other class is the mirror",max(abs(total(whyPoints(M[ks[0]],r))+total(w)-1) for w,r in zip(W,te)))
  print("all rows:",[(tbl.names[a],round(v,3)) for a,v in big(crowd(W))])
  a0=big(crowd(W))[0][0]; print("scorecard",tbl.names[a0],[(T.show(b[1]),T.show(b[2]),round(p,3)) for b,p in M[k][1].items() if b[0]==a0])
  i=max(range(len(te)),key=lambda i:total(W[i])); print("one row: start",round(W[i][0],3),[(tbl.names[a],te[i][a],round(v,3)) for a,v in big(W[i][1])],"total",round(total(W[i]),3),"actual",te[i][at])
  tbl,tr,te=T.half(T.EG); y=lambda r:T.disty(tbl,r); t=T.Tbl(tbl.names,tr); tree=T.Tree(t,y); W=[whyTree(tree,r) for r in te]; f=T.regress(t,y)
  print("\nREGRESS auto93 leaves",leaves(tree),"| largest error vs enuf",max(abs(total(w)-f(r)) for w,r in zip(W,te)))
  print("all rows:",[(tbl.names[a],round(v,3)) for a,v in big(crowd(W))])
  i=max(range(len(te)),key=lambda i:total(W[i])); print("one row: start",round(W[i][0],3),[(tbl.names[a],te[i][a],round(v,3)) for a,v in big(W[i][1])],"total",round(total(W[i]),3),"actual",round(y(te[i]),3))
  tree=T.planner(tbl.names,tr[:45]); p,lf=best(tree); print("\nPLAN auto93, 45 labels, leaves",leaves(tree)); T.branches(tree,tbl.names)
  print("best leaf: n",lf.here.n,"mean",round(lf.here.mu,2),"path",[(tbl.names[b[0]],T.show(b[1]),T.show(b[2]),yes) for b,yes in p],"middle",{tbl.names[a]:T.show(lf.cols[a].mid()) for a in tree.pull})
  ch={}; 
  for r in te:
    for a,(u,v) in enumerate(zip(r,T.plan(tree,r))):
      if u!=v: ch[a]=ch.get(a,0)+1/len(te)
  print("all rows: share changed",[(tbl.names[a],round(v,2)) for a,v in big(ch)])
  r=te[i]; n=T.plan(tree,r); top=max(tree.pull.values()); print("one row",[(tbl.names[a],T.show(r[a]),T.show(n[a]),round(T.gap(tree.cols[a],r[a],n[a])*tree.pull[a]/top,2)) for a in tree.pull if r[a]!=n[a]],"from leaf",round(T.leaf(tree,r).here.mu,2),"to",round(T.leaf(tree,n).here.mu,2))
  sys.exit()
L=open(sys.argv[1]).read().split("\n"); out={}
def note(k,v): out.setdefault(k,[]).append(v)
if "/in/" in sys.argv[1]:
  tbl=T.read(L[0]); pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]; task,file="plan",L[0]
  for l in L[1:]:
    if l[:4]!="rnd\t": continue
    _,a,b=l.split("\t"); tree=T.planner(tbl.names,pick(a)); p,lf=best(tree); note("x",len(tbl.x)); note("path",len({b[0] for b,_ in p})); note("leafn",lf.here.n); note("leaves",leaves(tree)); ch={}; R=pick(b)
    for r in R:
      c=[i for i,(u,v) in enumerate(zip(r,T.plan(tree,r))) if u!=v]; note("row",len(c))
      for i in c: ch[i]=1
    note("ever",len(ch))
else:
  task,file,at=L[0],L[1],int(L[2])-1; tbl=T.read(file); cls=task=="classify"; pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]; memo={}
  def dy(r):
    if id(r) not in memo: memo[id(r)]=T.disty(tbl,r)
    return memo[id(r)]
  y=(lambda r:r[at]) if cls or at>=0 else dy
  for l in [l for l in L[3:] if l.strip()]:
    _,tr,te=l.split("\t"); tr,te=pick(tr),pick(te); [y(r) for r in tr]; t=T.Tbl(tbl.names,tr); note("x",len(t.x))
    if cls:
      ks=sorted({y(r) for r in tr},key=str); M={k:Points(t,lambda r:y(r)==k) for k in ks}; W=[{k:whyPoints(M[k],r) for k in ks} for r in te]; f=T.classify(t,y)
      note("err",max(abs(total(w[k])-g[k]) for w,r in zip(W[:50],te) for g in[f(r)] for k in ks)); tops=[w[max(ks,key=lambda k:total(w[k]))] for w in W]; note("classes",len(ks))
      for lab,k in KS(len(t.x)).items():
        g=[{c:total(w[c],k) for c in ks} for w in W]; note("top"+lab,100*mean(auc([(s.get(c,0),y(r)==c) for s,r in zip(g,te)]) for c in {y(r) for r in te}))
    else:
      tree=T.Tree(t,y); tops=[whyTree(tree,r) for r in te]; mu=mean(map(y,tr)); note("err",max(abs(total(w)-T.smooth(tree,r)) for w,r in zip(tops,te))); note("leaves",leaves(tree))
      for lab,k in KS(len(t.x)).items(): note("top"+lab,100*(1-sum(abs(total(w,k)-y(r)) for w,r in zip(tops,te))/(sum(abs(mu-y(r)) for r in te)+1e-32)))
    note("row",mean(sum(v!=0 for v in d.values()) for _,d in tops)); note("row80",mean(need(d) for _,d in tops)); c=crowd(tops); note("all",len(c)); note("all80",need(c))
for k,v in out.items(): print(task,file.split("moot/")[1],k,"%.8g"%(max(v) if k=="err" else mean(v)),sep="\t")
