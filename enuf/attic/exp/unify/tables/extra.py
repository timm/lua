import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.argv=["x"]
import enuf_rq as Q
from enuf_rq import *
NUM=(TASKS[0],TASKS[2])
Q.ABLATE.clear(); Q.ABLATE.update({
 "ENUF":(ALL,{},{}),
 "BUDGET=25":(O,dict(budget=25),{}),"BUDGET=100":(O,dict(budget=100),{}),"BUDGET=200":(O,dict(budget=200),{}),
 "RATE=0.25":(NUM,dict(rate=.25),{}),"RATE=1":(NUM,dict(rate=1),{}),
 "KRATE=0.05":(C,dict(krate=.05),{}),"KRATE=0.2":(C,dict(krate=.2),{}),
 "FEW=5":(ALL,dict(few=5),{}),"FEW=80":(ALL,dict(few=80),{}),
 "PART=2":(ALL,dict(part=2),{}),"PART=5":(ALL,dict(part=5),{}),
 "TOP=3":(ALL,dict(top=3),{}),"TOP=10":(ALL,dict(top=10),{})})
if __name__=="__main__":
  print({k:vars(the)[k] for k in "bins leaf budget few rate krate rounds top part".split()})
  rows=run_all("design","rq5x",ablate)
  got={(r[1],r[3],r[4]):r for r in rows}
  for w in Q.ABLATE:
    print(f"{w:12}",end="")
    for t in TASKS:
      ds=[(v[5]-got[t,f,"ENUF"][5],v[7]) for (t1,f,x),v in got.items() if t1==t and x==w]
      print(f"{mean(d for d,_ in ds):+8.1f}" if ds else f"{'':>8}",end="")
    ch=[v[7] for (t,f,x),v in got.items() if t=="optimize" and x==w]; print("   changes %.1f"%mean(ch) if ch else "")
