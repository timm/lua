import sys,os,time; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T; from enuf_eg import auc
mode=sys.argv[1]; L=open(sys.argv[2]).read().split("\n"); task,file,at=L[0],L[1],int(L[2])-1
tbl=T.read(file); cls=task=="classify"; pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]; memo={}
def dy(r):
  if id(r) not in memo: memo[id(r)]=T.disty(tbl,r)
  return memo[id(r)]
y=(lambda r:r[at]) if cls or at>=0 else dy; x=n=0
for l in [l for l in L[3:] if l.strip()][:1 if mode=="time" else None]:
  _,tr,te=l.split("\t"); tr,te=pick(tr),pick(te)
  for r in tr: y(r)
  t0=time.process_time(); g=(T.classify if cls else T.regress)(T.Tbl(tbl.names,tr),y); got=[g(r) for r in te]; t0=time.process_time()-t0; n+=1
  if mode=="time": x=t0
  elif cls: x+=100*T.mean(auc([(s.get(k,0),y(r)==k) for s,r in zip(got,te)]) for k in {y(r) for r in te})
  else: mu=T.mean(map(y,tr)); x+=100*(1-sum(abs(a-y(r)) for a,r in zip(got,te))/(sum(abs(mu-y(r)) for r in te)+1e-32))
print(task,file.split("moot/")[1],"%.4f"%(x/n),sep="\t")
