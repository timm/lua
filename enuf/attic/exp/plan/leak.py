import sys,os,random; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import tree as T
L=open(sys.argv[1]).read().split("\n"); tbl=T.Tbl(T.csv(L[0])); pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]; n=bad=over=0
for l in L[1:]:
  if l[:4]!="rnd\t": continue
  _,lb,td=l.split("\t"); a=set(lb.split()); over+=len(a&set(td.split()))
  lab=T.clone(tbl,pick(lb)); t=T.Tree(lab,lambda r:T.disty(lab,r),T.Num)
  for r in pick(td):
    hid=r[:]
    for y in tbl.cols.y: hid[y]=random.choice(["?",-1e9,1e9])
    p,q=T.plan(t,r),T.plan(t,hid); n+=1; bad+=any(p[x]!=q[x] for x in tbl.cols.x)
print(n,bad,over)
