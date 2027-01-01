import sys,os
who=os.environ["WHO"]; sys.argv=["x"]
sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf/attic/exp/unify/etc"))
from mess import *
if __name__=="__main__":
  out=open(f"solo_{who}.tsv","w")
  for j in jobs("design"):
    if who=="TabICL" and j.task!="optimize": continue
    print(j.set,j.task,j.kind,j.file,who,*score(j,rival(who)),sep="\t",file=out,flush=True)
