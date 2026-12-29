import sys,os,time; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf")); sys.dont_write_bytecode=True
import enuf as T
L=open(sys.argv[1]).read().split("\n"); tbl=T.read(L[0]); pick=lambda s:[tbl.rows[int(i)-1] for i in s.split()]; sec=0
for l in L[1:]:
  if l[:4]!="rnd\t": continue
  _,lb,td=l.split("\t"); lb,td=pick(lb),pick(td); t0=time.process_time(); t=T.planner(tbl.names,lb); P=[T.plan(t,r) for r in td]; sec+=time.process_time()-t0
  for p in P: print("py",*[repr(float(x)) if type(x) is float else x for x in p],sep="\t")
print(sec,file=open("out/t."+sys.argv[1].split("/")[-1],"w"))
