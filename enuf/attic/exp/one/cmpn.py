from lib4 import *
rd=lambda f:{(l.split("\t")[0],l.split("\t")[1]):float(l.split("\t")[2]) for l in open(f)}
a,b,ta,tb=rd("py.score"),rd("pn.score"),rd("tt.pypy3"),rd("tn.time")
for task,t in(("classify",CLS),("regress",REG)):
  D={f:v for (k,f),v in b.items() if k==task}; K=[(task,match(f,D)) for f in t["sets"]]; d=[b[k]-a[k] for k in K]
  V={k:v for k,v in t["V"].items() if k!="enuf rules"}; V["enuf.py"]=[b[k] for k in K]
  print(task,len(K),"old %.2f new %.2f"%(st.mean(a[k] for k in K),st.mean(b[k] for k in K)),"diff %+.2f+-%.2f max |%.2f|"%(st.mean(d),st.stdev(d)/len(d)**.5,max(map(abs,d))),"rank",rank({k:[-x for x in v] for k,v in V.items()}),"| secs old mean %.2f max %.1f new mean %.2f median %.2f max %.1f"%(st.mean(ta[k] for k in K),max(ta[k] for k in K),st.mean(tb[k] for k in K),st.median(tb[k] for k in K),max(tb[k] for k in K)))
import glob
A,B=[{r["file"]:r for r in map(json.loads,open("../plan/"+f))} for f in("res11.json","res12.json")]; d=[B[f]["py"]-A[f]["py"] for f in A]; ts=[float(open(f).read()) for f in glob.glob("../plan/out12/t.*")]
print("plan",len(B),"old %.2f new %.2f"%tuple(st.mean(r["py"] for r in x.values()) for x in(A,B)),"chg %.2f %.2f"%tuple(st.mean(r["py_chg"] for r in x.values()) for x in(A,B)),"diff %+.2f+-%.2f max |%.2f|"%(st.mean(d),st.stdev(d)/len(d)**.5,max(map(abs,d))),"secs mean %.2f max %.1f"%(st.mean(ts),max(ts)))
