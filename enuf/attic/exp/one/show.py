# Print one median-size explanation per task: the first test row (first fold)
# whose explanation has that many effects.   Usage: python3 show.py DIR (made by ../plan/mk50.py)
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T
from glob import glob
def get(f,plan=0):
  L=open(f).read().split("\n"); file=L[0] if plan else L[1]; tbl=T.read(file)
  _,a,b=[l for l in L[0 if plan else 3:] if l[:4]=="rnd\t" or (not plan and l.strip())][0].split("\t")
  return tbl,(0 if plan else int(L[2])-1),*[[tbl.rows[int(i)-1] for i in s.split()] for s in(a,b)]
s=lambda v:"%.4g"%v if isinstance(v,float) else str(v)
def cls(name,n):
  tbl,at,tr,te=get(glob("folds4k/classify@*"+name)[0]); t=T.Tbl(tbl.names,tr); ks=sorted({r[at] for r in tr}); P={k:T.Points(t,lambda r:r[at]==k) for k in ks}
  seen=0
  for i,r in enumerate(te):
    W={k:T.weighPoints(*P[k],r) for k in ks}; S={k:T.total(*W[k],t.x) for k in ks}; k=max(S,key=S.get); mu,e=W[k]; top=T.top(e,t.x)
    if len(top)!=n: continue
    print("\nCLASSIFY",name,"test row",i,"actual",r[at],"says",k,"scores",S,"start %.3f"%mu); run=mu
    for c in top:
      b=[b for b in P[k][1] if b[0]==c and T.has(b,r)][0]; run+=e[c]; print("  ",tbl.names[c],s(r[c]),"bin",s(b[1]),s(b[2]),"%+.4f"%e[c],"%.3f"%run)
    print("   left out sum %+.4f"%sum(v for c,v in e.items() if c not in top)); seen+=1
    if seen==2: break
def reg(name,n):
  tbl,at,tr,te=get(glob("folds4k/regress@*"+name)[0]); t=T.Tbl(tbl.names,tr); y=(lambda r:r[at]) if at>=0 else (lambda r:T.disty(tbl,r)); m=T.Tree(t,y); print("\nREGRESS",name,"y=",tbl.names[at] if at>=0 else "disty")
  seen=0
  for i,r in enumerate(te):
    mu,e=T.weighTree(m,r); top=T.top(e,t.x)
    if len(top)!=n: continue
    print(" test row",i,"actual",s(y(r)),"says %.4g"%T.total(mu,e,t.x),"start %.4g"%mu)
    for c in top: print("  ",tbl.names[c],s(r[c]),"%+.4g"%e[c])
    seen+=1
    if seen==2: break
def plan(name,n):
  tbl,_,tr,te=get(glob(sys.argv[1]+"/in/"+name+".txt")[0],1); m=T.planner(tbl.names,tr); seen=0
  print("\nPLAN",name,"goals",[(tbl.names[c],v) for c,v in tbl.y.items()])
  for i,r in enumerate(te):
    p=T.plan(m,r); w,e=T.weighPlan(m,r); top=T.top(e,tbl.x)
    if sum(a!=b for a,b in zip(r,p))!=n: continue
    x=lambda q:min(te,key=lambda z:sum(T.gap(tbl.cols[c],q[c],z[c])**2 for c in tbl.x)); z=x(p); big=sum(e[c] for c in top)
    print(" test row",i,"leaf %.2f to %.2f"%(T.leaf(m,r).here.mu,T.leaf(m,p).here.mu),"| disty now %.2f, nearest held-out row to plan %.2f"%(T.disty(tbl,r),T.disty(tbl,z)),"goals",[(tbl.names[c],s(r[c]),s(z[c])) for c in tbl.y])
    for c in top: print("  ",tbl.names[c],s(r[c]),"->",s(p[c]),"share %.0f%%"%(100*e[c]/big))
    seen+=1
    if seen==2: break
cls("jedit-4.1.csv",8); reg("Apache_AllMeasurements.csv",4); plan("pom3d.csv",5); plan("storm.csv",5)
