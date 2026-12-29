# Per plan set, first draw: how often are plans needless, harmful, fractional?
# Judged by the nearest real test row.  Usage: pypy3 planok.py ../plan/in/F.txt
import sys,os; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T
L=open(sys.argv[1]).read().split("\n"); tbl=T.read(L[0]); _,a,b=[l for l in L if l[:4]=="rnd\t"][0].split("\t"); tr,te=[[tbl.rows[int(i)-1] for i in s.split()] for s in(a,b)]
m=T.planner(tbl.names,tr); best=m
while best.bin: best=min(best.no,best.yes,key=lambda t:t.here.mu)
whole={c for c in tbl.x if isinstance(tbl.cols[c],T.Num) and all(r[c]=="?" or r[c]==int(r[c]) for r in tbl.rows)}
near=lambda q:min(te,key=lambda z:sum(T.gap(tbl.cols[c],q[c],z[c])**2 for c in tbl.x))
O={0:[0]*5,1:[0]*5}
for r in te:
  p=T.plan(m,r); o=O[T.leaf(m,r) is best]; d0=T.disty(tbl,r); d1=T.disty(tbl,near(p)); ch=[c for c in tbl.x if p[c]!=r[c]]
  for i,v in enumerate((1,len(ch)>0,d1<d0-.01,d1>d0+.01,any(c in whole and p[c]!=int(p[c]) for c in ch))): o[i]+=v
print(L[0].split("moot/")[1],*O[0],*O[1],sep="\t")
