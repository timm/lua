import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.argv=["x"]
import enuf_rq as Q
from enuf_rq import *
LESS=(ALL,dict(top=3,part=MANY),{})
def both(job):
  return [tuple(r[:4])+(w,)+tuple(r[5:]) for w,a in (("ENUF",(ALL,{},{})),("less",LESS)) for r in variant(a,explained,job)]
if __name__=="__main__":
  rows=run_all("design","rq2less",both)
  def pc(ns): ns=sorted(ns); return [ns[len(ns)*p//100] for p in (10,25,50,75,90)]
  for t in ("regress","classify","optimize"):
    for w in ("ENUF","less"):
      rs=[r for r in rows if r[1]==t and r[4]==w]; print(t,w,len(rs),pc([r[5] for r in rs]),"table",pc([r[6] for r in rs]))
