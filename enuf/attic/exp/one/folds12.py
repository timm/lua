# Splits for the paper's 12 "config. systems" regressions, which folds4k.py
# missed. Same protocol: 5 splits; at most 4000 train, 1000 test rows.
# Usage: pypy3 folds12.py     (writes folds12/)
import glob,os,sys
sys.path.insert(0,os.path.expanduser("~/gh/enuf-dev/")); sys.dont_write_bytecode=True
from data import Tbl; from lib import csv,xval
M=os.path.expanduser("~/gits/moot/")
for file in sorted(glob.glob(M+"optimize/systems/*.csv")):
  tbl=Tbl(csv(file)); Y=list(tbl.cols.y); print(os.path.basename(file),len(tbl.rows),"goals",[tbl.cols.names[a] for a in Y],flush=True)
  if len(Y)!=1: continue
  at=Y[0]; pos={id(r):i+1 for i,r in enumerate(tbl.rows)}; s=lambda rs:" ".join(str(pos[id(r)]) for r in rs)
  L=["0\t%s\t%s"%(s(tr[:4000]),s(te[:1000])) for tr,te in xval([r for r in tbl.rows if r[at]!="?"],5)]
  open("folds12/regress@"+file[len(M):].replace("/","@"),"w").write("\n".join(["regress",file,str(at+1)]+L)+"\n")
