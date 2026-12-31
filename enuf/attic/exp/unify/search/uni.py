import sys, enuf
from enuf_rq import *
# one model for all tasks: per class (or the number itself), score each column
def model(tbl, y, of, how):
  tree=Tree(tbl,y,of); ks=list(tree.here.has) if of is Sym else [None]
  bs=list(bins(tree)) if how!="steps" else []
  sc={}
  for k in ks:
    y1=(lambda r,k=k: y(r)==k) if of is Sym else y
    if how=="resid":
      g={id(r):total(tree.here.mean(k),steps(tree,r,k)) for r in tbl.rows}
      y2=lambda r: y1(r)-g[id(r)]
    else: y2=y1
    sc[k]=enuf.binScores(tbl.rows,y2,bs) if bs else {}
  w={"half":.5,"steps":1,"resid":1,"bins":0}[how]
  def f(row):
    held=[b for b in bs if has(b,row)]; out={}
    for k in ks:
      e={at:w*v for at,v in steps(tree,row,k).items()} if w else {}
      for b in held: e[b[0]]=e.get(b[0],0)+sc[k][b]
      out[k]=e
    return out
  return tree,f
def pred(how):
  def reg(tbl,y):
    tree,f=model(tbl,y,Num,how); return lambda rows:[total(tree.here.mu,top(tree,f(r)[None])) for r in rows]
  def cls(tbl,y):
    tree,f=model(tbl,y,Sym,how); return lambda rows:[{k:total(tree.here.mean(k),top(tree,e)) for k,e in f(r).items()} for r in rows]
  return reg,cls
def opt(how):
  def learn(tbl,y):
    tree,f=model(tbl,y,Num,how); best=tree
    while best.bin: best=min(best.yes,best.no,key=lambda t:t.here.mu)
    mid={at:snap(tbl,at,best.tbl.cols[at].mid()) for at in tree.seen if best.tbl.cols[at].n}
    want=f([mid.get(at,"?") for at in range(len(tbl.names))])[None]
    def plan(r):
      e=f(r)[None]; d={at:max(0,e.get(at,0)-want.get(at,0)) for at in mid if r[at]!=mid[at]}
      new=top(tree,d); return [mid[at] if at in new else v for at,v in enumerate(r)]
    return lambda rows:[plan(r) for r in rows]
  return learn
ARMS={"now":ENUF}
for h in ("half","steps","resid","bins"):
  r,c=pred(h); ARMS[h]=dict(regress=r,classify=c,optimize=opt(h))
def go(job): return [(job.set,job.task,job.kind,job.file,w,*score(job,l)) for w,l in ARMS.items()]
if __name__=="__main__":
  rows=[r for rs in pmap(go,jobs("design")) for r in rs]; save("uni",rows); report(rows)
