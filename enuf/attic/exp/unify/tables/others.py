# other optimizers, under the paper's current rig (as enuf_rq.improve): same rows, 50 random labels, "keep" changes
import os,sys,random,time,io,contextlib,warnings
warnings.filterwarnings("ignore")
WHO,NJ,BUD=os.environ["WHO"],int(os.environ.get("NJ","6")),int(os.environ.get("BUD","50")); sys.argv=["x"]
H=os.path.expanduser
sys.path[:0]=[H("~/gits/timm/lua/enuf/attic/exp/unify"),H("~/gh/balsa-dev/notbad")]
from enuf_rq import *
import notbad_eg as N
the.budget=BUD; N.the.rlsteps=3000
MK=dict(Random=N.randk,Alves=N.alves,XTREE=N.xtree,SA=N.sa,NSGA3=N.nsga3,CFRL=lambda d,l:N.cfrl(d,l,True))
def learner(tbl,y):
  st=random.getstate(); random.seed(1); N.the.seed=1
  rows=[list(r) for r in tbl.rows]
  data=N.Tbl([list(tbl.names)]+rows)
  lab=N.clone(data,rows,N.Labels); lab.train=rows
  plan=MK[WHO](data,lab); k=max(the.top,ceil(len(tbl.x)/the.part))
  def run(todo):
    todo=[list(r) for r in todo]
    if hasattr(plan,"prep"): plan.prep(todo,k)
    out=[plan(r,k) for r in todo]
    random.setstate(st)
    return out
  return run
def go(j):
  try: return (j.set,j.task,j.kind,j.file,WHO,*score(j,{"optimize":learner}))
  except Exception as e:
    import traceback; return ("ERR",j.file,traceback.format_exc()[-300:].replace("\n"," | "))
if __name__=="__main__":
  js=[j for j in jobs("design") if j.task=="optimize"]
  if os.environ.get("ONLY"): js=[j for j in js if any(x in j.file for x in os.environ["ONLY"].split(","))]
  if os.environ.get("LIM"): js=js[:int(os.environ["LIM"])]
  out=open(f"{WHO}_{BUD}.tsv","w")
  with get_context("spawn" if WHO in("CFRL","NSGA3") else "fork").Pool(NJ) as p:
    for r in p.imap_unordered(go,js): print(*r,sep="\t",file=out,flush=True); print(*r[:1],r[3][-30:] if r[0]!="ERR" else r[1:],r[5:],flush=True)
  print("done",WHO,len(js))
