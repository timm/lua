# Does resampling each class's training rows help classify?
#   cap: at most n rows per class; up: repeat rare rows until there are n
# Usage: pypy3 cap.py folds4k/FILE   (task,file,arm,auc)
import sys,os,random; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T; from enuf_eg import auc
ARMS=dict(all=(0,0),cap200=(200,0),up200=(0,200),both200=(200,200),cap500=(500,0),both500=(500,500))
def resample(rows,y,cap,up):
  D={}; out=[]
  for r in rows: D.setdefault(y(r),[]).append(r)
  for k in sorted(D,key=str):
    v=D[k]
    if cap and len(v)>cap: v=random.sample(v,cap)
    if up and len(v)<up: v=v+random.choices(v,k=up-len(v))
    out+=v
  return out
L=open(sys.argv[1]).read().split("\n"); task,file,at=L[0],L[1],int(L[2])-1
tbl=T.read(file); pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]; y=lambda r:r[at]; S={}; n=0
for l in [l for l in L[3:] if l.strip()]:
  _,tr,te=l.split("\t"); tr,te=pick(tr),pick(te); n+=1
  c={}; [c.__setitem__(y(r),c.get(y(r),0)+1) for r in tr]; S["_min"]=S.get("_min",0)+min(c.values()); S["_max"]=S.get("_max",0)+max(c.values())
  for a,(cap,up) in ARMS.items():
    random.seed(n); g=T.classify(T.Tbl(tbl.names,resample(tr,y,cap,up) if cap or up else tr),y); got=[g(r) for r in te]
    S[a]=S.get(a,0)+100*T.mean(auc([(s.get(k,0),y(r)==k) for s,r in zip(got,te)]) for k in {y(r) for r in te})
for a,v in S.items(): print(task,file.split("moot/")[1],a,"%.4f"%(v/n),sep="\t")
