# Two what-ifs for enuf.py. DESIGN DATA ONLY. The judge (enuf_rq.py) never changes.
#  once : cut each column once, at the start; the tree reuses those cuts
#  y7   : goals cut into 7 equal-frequency bins (optimize: bin number 0..1; regress: bin's mean)
#  yrank: optimize goals as percentiles (equal frequency, no binning)
import sys, os, importlib.util
from bisect import bisect_right, bisect_left
from enuf_rq import *
spec=importlib.util.spec_from_file_location("enufnew",HERE+"/enuf.py"); new=importlib.util.module_from_spec(spec); spec.loader.exec_module(new)
CUTS={}; split0=new.treeSplit
def splitOnce(tbl,y,of):
  most,out=1E-12,None
  for at in tbl.x:
    xys=[(r[at],y(r)) for r in tbl.rows if r[at]!="?"]
    all=new.adds((v for _,v in xys),of()); col=tbl.cols[at]
    if type(col) is new.Sym: todo=col.splits(xys,of)
    else:
      cuts=CUTS[at]; bins=[of() for _ in range(len(cuts)+1)]
      for x,v in xys: bins[bisect_right(cuts,x)].add(v)
      def go(cuts=cuts,bins=bins,xys=sorted(xys,key=lambda p:p[0])):
        yes,n=of(),0
        for c in cuts:
          while n<len(xys) and xys[n][0]<c: yes.add(xys[n][1]); n+=1
          if yes.n: yield yes,-new.BIG,c
      todo=go()
    for yes,lo,hi in todo:
      if min(yes.n,all.n-yes.n)>=the.leaf:
        gain=all.spread()-yes.spread()-(all-yes).spread()
        if gain>most: most,out=gain,(at,lo,hi)
  return out
def cutsOf(vs):
  vs=sorted(vs); return sorted(set(vs[::max(1,len(vs)//the.bins)][:the.bins]))[1:]
def goals(tbl,how):
  def one(at):
    vs=sorted(r[at] for r in tbl.rows if r[at]!="?")
    if how=="y7": cs=cutsOf(vs); return lambda v: bisect_right(cs,v)/max(1,len(cs))
    return lambda v:(bisect_left(vs,v)+bisect_right(vs,v))/2/len(vs)
  fs=[(at,one(at),tbl.names[at][-1]=="+") for at in tbl.y]
  return cache(lambda r:100*(sum((f(r[at])-b)**2 for at,f,b in fs)/len(fs))**.5)
def learner(task,arm):
  def learn(tbl,y):
    t=new.Tbl([tbl.names,*tbl.rows])
    if arm=="once":
      CUTS.clear(); CUTS.update({at:cutsOf(r[at] for r in t.rows if r[at]!="?") for at in t.x if type(t.cols[at]) is new.Num})
      new.treeSplit=splitOnce
    if arm in("y7","yrank"):
      if task=="optimize": y=goals(t,arm)
      else:
        vs=[y(r) for r in t.rows]; cs=cutsOf(vs); g={}
        for v in vs: g.setdefault(bisect_right(cs,v),[]).append(v)
        m={k:mean(v) for k,v in g.items()}; y0=y; y=lambda r:m[bisect_right(cs,y0(r))]
    try: g=getattr(new,task)(t,y)
    finally: new.treeSplit=split0
    return lambda rows:[g(r) for r in rows]
  return learn
ARMS=dict(regress=["now","once","y7"],classify=["now","once"],optimize=["now","once","y7","yrank"])
def go(j): return [(j.set,j.task,j.kind,j.file,a,*score(j,{j.task:learner(j.task,a)})) for a in ARMS[j.task]]
if __name__=="__main__":
  rows=[r for rs in pmap(go,jobs("design")) for r in rs]; save("tests2",rows); report(rows)
