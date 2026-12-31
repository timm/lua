import sys,os
who,data,nj=os.environ["WHO"],os.environ["DATA"],int(os.environ["NJ"]); sys.argv=["x"]
sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf/attic/exp/unify/etc"))
from mess import *
def go(j): return (j.set,j.task,j.kind,j.file,who,*score(j,rival(who)))
if __name__=="__main__":
  the.jobs=nj; out=open(f"/private/tmp/claude-502/s/188918756136/scratchpad/rerun_{who}_{data}.tsv","w")
  js=[j for j in jobs(data) if j.task=="optimize"]
  with get_context("spawn" if who=="TabICL" else "fork").Pool(nj) as pool:
    for r in pool.imap_unordered(go,js): print(*r,sep="\t",file=out,flush=True)
  print("done",who,data,len(js))
