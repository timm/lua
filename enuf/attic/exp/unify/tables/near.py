# Does the judge (nearest neighbor among N random test rows) need N>128?  DESIGN data only.
# 50 times: pick a big enough table at random; train ENUF on 50 rows; change 100 test rows;
# then, for each N, find the nearest neighbor of each changed row among N random other test rows.
# Rules fixed before running. "N_j better than N_i" = lower mean distance-to-ideal of the neighbors found, by
#   any amount; or by over 5 win points ("close" in the paper); or by a statistically better rank (as in the paper).
# Also: how often does the judge pick the better of two real rows (that differ by >10 win points)?
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); sys.argv=["x"]
from enuf_rq import *
NS=[128,256,512,1024]; TRIALS=50; NEED=2*(NS[-1]+the.todo)
HEREN=os.path.dirname(os.path.abspath(__file__))+"/"
def rowsOf(j): return sum(1 for _ in open(os.path.expanduser(f"{the.moot}/{j.file}")))-1
def trial(a):
  n,j=a; random.seed(n+1)
  tbl,y=load(j); ys=[y(r) for r in tbl.rows]; unit=(mean(ys)-min(ys)+1e-32)/100
  rows=random.sample(tbl.rows,len(tbl.rows)); m=len(rows)//2; train,test=rows[:m],rows[m:]; todo=random.sample(test,the.todo)
  few=Tbl([tbl.names,*train[:the.budget]]); plan=optimize(few,yfun(few)); new=[plan(r) for r in todo]
  out=[]
  for N in NS:
    near=[random.sample([r1 for r1 in test if r1 is not r],N) for r in todo]
    t0=time.time()
    after=[y(closest(tbl,r1,rs))/unit for r1,rs in zip(new,near)]; secs=time.time()-t0
    before=[y(closest(tbl,r,rs))/unit for r,rs in zip(todo,near)]
    true=[y(r)/unit for r in todo]
    pairs=[(p,q) for p in range(len(todo)) for q in range(p) if abs(true[p]-true[q])>10]
    ok=100*mean(1 if (before[p]-before[q])*(true[p]-true[q])>0 else .5 if before[p]==before[q] else 0 for p,q in pairs) if pairs else None
    out.append((N,after,mean(before)-mean(after),ok,secs))
  return n,j.kind,j.file,out
if __name__=="__main__":
  js=[j for j in jobs("design") if j.task=="optimize"]; big=[j for j in js if rowsOf(j)>=NEED]
  print(f"{len(big)} of {len(js)} optimization tables have at least {NEED} rows")
  random.seed(1); todo=[(n,random.choice(big)) for n in range(TRIALS)]
  with get_context("fork").Pool(7) as p: res=sorted(p.imap_unordered(trial,todo),key=lambda r:r[0])
  with open(HEREN+"near.tsv","w") as fp:
    for n,k,f,out in res:
      for N,after,win,ok,secs in out: print(n,k,f,N,f"{mean(after):.3f}",f"{win:.3f}",ok,f"{secs:.3f}",sep="\t",file=fp)
  print("tables used:",len({r[2] for r in res}))
  for i,N in enumerate(NS):
    print(N,"win",round(mean(r[3][i][2] for r in res),1),"| right pair %",round(median([r[3][i][3] for r in res if r[3][i][3] is not None]),1),"| secs",round(mean(r[3][i][4] for r in res),2))
  for i,a in enumerate(NS):
    for k,b in list(enumerate(NS))[i+1:]:
      d=[mean(r[3][i][1])-mean(r[3][k][1]) for r in res]; st=sw=0
      for r in res:
        rk=rank({"a":r[3][i][1],"b":r[3][k][1]}); st+=rk["b"]<rk["a"]; sw+=rk["a"]<rk["b"]
      print(f"{b} vs {a}: better {sum(x>1e-9 for x in d)}, worse {sum(x<-1e-9 for x in d)}; by>5: better {sum(x>5 for x in d)}, worse {sum(x<-5 for x in d)}; stats: better {st}, worse {sw}; mean gain {mean(d):+.2f}")
