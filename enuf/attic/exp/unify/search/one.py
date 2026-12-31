# One rule: every bin fixes a share of the errors of its rows. DESIGN DATA ONLY.
import sys
from enuf_rq import *
def quant(tbl):                 # BINS ranges per column, no tree needed
  for at in tbl.x:
    vs=sorted({r[at] for r in tbl.rows if r[at]!="?"}) if type(tbl.cols[at]) is Sym else sorted(r[at] for r in tbl.rows if r[at]!="?")
    if not vs: continue
    if type(tbl.cols[at]) is Sym:
      for v in vs: yield at,v,v
    else:
      size=max(1,len(vs)//the.bins); cut=sorted(set(vs[::size][:the.bins]))[1:]
      e=[-BIG,*cut,BIG]
      for lo,hi in zip(e,e[1:]): yield at,lo,hi
def kids(tree):                 # tree nodes, root first (breadth is not needed)
  if tree.bin:
    for t in (tree.yes,tree.no): t.at=tree.bin[0]; yield t; yield from kids(t)
def learn(tbl,y,of,a):          # -> tree, start per class, score fn
  the.leaf=a.leaf
  tree=Tree(tbl,y,of) if a.src!="quant" or a.opt=="leaf" else None
  the.leaf=3
  here=tree.here if tree else adds(map(y,tbl.rows),of())
  cols=[] if a.src=="tree" else list(quant(tbl)) if "quant" in a.src else list(bins(tree))
  ns=list(kids(tree)) if "tree" in a.src else []
  ids={id(r):n for n,r in enumerate(tbl.rows)}
  units=[]
  T=[("t%d"%n,t.at,[ids[id(r)] for r in t.tbl.rows]) for n,t in enumerate(ns)]
  for n,t in enumerate(ns): t.key="t%d"%n
  C=[(b,b[0],[n for n,r in enumerate(tbl.rows) if has(b,r)]) for b in cols]
  units=T+C if a.order=="tc" else C+T
  ks=list(here.has) if of is Sym else [None]; sc={}
  for k in ks:
    mu=here.mean(k); err=[(y(r)==k if of is Sym else y(r))-mu for r in tbl.rows]; s=dict.fromkeys([u[0] for u in units],0)
    e0=err[:]; V=sum(v*v for v in err)/len(err)
    for _ in range(a.rounds):
      if 'js' in a.mode: V=sum(v*v for v in err)/len(err)+1e-32
      for key,_,inn in units:
        if not inn: continue
        if 'js' in a.mode:
          m=sum(err[n] for n in inn)/len(inn); N=len(inn); z=N*m*m/V; d=a.rate*m*max(0,1-a.few/z) if z>0 else 0
        else: d=a.rate*sum(err[n] for n in inn)/(len(inn)+a.few)
        s[key]+=d
        for n in inn: err[n]-=d
    if 'st' in a.mode:
      g=[u-v for u,v in zip(e0,err)]; w=sum(p*q for p,q in zip(g,e0))/(sum(p*p for p in g)+1e-32); s={key:v*w for key,v in s.items()}
    sc[k]=s
  def f(row):
    held=[(b,b[0]) for b in cols if has(b,row)]
    t=tree
    if ns:
      while t.bin: t=t.yes if has(t.bin,row) else t.no; held.append((t.key,t.at))
    out={}
    for k in ks:
      e={}
      for key,at in held: e[at]=e.get(at,0)+sc[k][key]
      out[k]=e
    return out
  return o(tree=tree,here=here,f=f,cols=cols,sc=sc,C=C)
def keepers(tbl,s): return top(o(tbl=tbl),s)
def pred(a):
  def reg(tbl,y):
    m=learn(tbl,y,Num,a); return lambda rows:[total(m.here.mu,keepers(tbl,m.f(r)[None])) for r in rows]
  def cls(tbl,y):
    m=learn(tbl,y,Sym,a); return lambda rows:[{k:total(m.here.mean(k),keepers(tbl,e)) for k,e in m.f(r).items()} for r in rows]
  return reg,cls
def opt(a):
  def go(tbl,y):
    m=learn(tbl,y,Num,a)
    if a.opt=="leaf":
      best=m.tree
      while best.bin: best=min(best.yes,best.no,key=lambda t:t.here.mu)
      mid={at:snap(tbl,at,best.tbl.cols[at].mid()) for at in m.tree.seen if best.tbl.cols[at].n}
      want=m.f([mid.get(at,"?") for at in range(len(tbl.names))])[None]
    else:                       # best scoring bin of each column
      mid,want={},{}
      for b,at,inn in m.C:
        if len(inn)>=the.leaf and m.sc[None][b]<want.get(at,0):
          want[at]=m.sc[None][b]; vs=sorted(tbl.rows[n][at] for n in inn); mid[at]=vs[len(vs)//2]
    def plan(r):
      e=m.f(r)[None] if a.opt=="leaf" else {b[0]:m.sc[None][b] for b in m.cols if has(b,r)}
      new=keepers(tbl,{at:max(0,e.get(at,0)-want.get(at,0)) for at in mid if r[at]!=mid[at]})
      return [mid[at] if at in new else v for at,v in enumerate(r)]
    return lambda rows:[plan(r) for r in rows]
  return go
def arm(src,rate,rounds,few,opt1="leaf",order="tc",leaf=3,mode=""):
  a=o(src=src,rate=rate,rounds=rounds,few=few,opt=opt1,order=order,leaf=leaf,mode=mode); r,c=pred(a); return dict(regress=r,classify=c,optimize=opt(a))
ARMS={"now":ENUF}
def add(*l,**k): ARMS["/".join(map(str,[*l,*k.values()]))]=arm(*l,**k)
def one(j): 
  return [(j.set,j.task,j.kind,j.file,w,*score(j,l)) for w,l in ARMS.items()]
def half(which):                # alternate tables, within each task and kind
  seen={}
  for j in sorted(jobs("design"),key=lambda j:j.file):
    assert j.set=="design"; k=j.task,j.kind; seen[k]=seen.get(k,0)+1
    if which=="all" or seen[k]%2==(which=="a"): yield j
def table(rows,by=("regress","classify","optimize")):
  g={}
  for r in rows: g.setdefault(r[4],{}).setdefault((r[1],r[2]),[]).append(r[5])
  heads=[(t,k) for t in by for k in ("se","nonse")]
  print(f"{'':26}",*[f"{t[:4]}-{k[:3]:4}" for t,k in heads],"  sum of diffs")
  base=g["now"]
  for w,d in g.items():
    ms=[mean(d[h]) for h in heads]; ds=[mean(d[h])-mean(base[h]) for h in heads]
    print(f"{w:26}",*[f"{m:8.1f}" for m in ms],f"{sum(ds):8.1f}")
def main(name,which):
  size=lambda j: os.path.getsize(os.path.expanduser(f"{the.moot}/{j.file}"))
  rows=[r for rs in pmap(one,sorted(half(which),key=size)) for r in rs]; save(name,rows); table(rows); sys.stdout.flush()
