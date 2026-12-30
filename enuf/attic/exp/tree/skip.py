# When should an optimizer leave a row alone? Design data only.
# Run: pypy3 -B skip.py
import sys; ARG=sys.argv[1:]; sys.argv=["x"]
import os; D=os.path.dirname(os.path.abspath(__file__))
exec(open(D+"/three.py").read().split("if sys.argv[1:]==")[0]); load()
from statistics import mean
def leaf(t,r):
  while t.bin: t=t.yes if T.has(t.bin,r) else t.no
  return t
def job(f):
  file=open(D+"/../plan/in/"+f.replace(".json",".txt")).readline().strip(); tbl=E.read(file); R=[tuple(r) for r in tbl.rows]
  ys=[E.disty(tbl,r) for r in R]; unit=E.mean(ys)-min(ys)+1e-32; dist=lambda a,b:sum(E.gap(tbl.cols[c],a[c],b[c])**2 for c in tbl.x)
  G={k:[] for k in V}; C={k:[] for k in V}; S={k:0 for k in V}; same=[]
  for q in json.load(open(D+"/../plan/in/"+f)):
    t=ymk(tbl.names,[R[i] for i in q["train"][:50]]); y=T.yfun(t); plan=T.optimize(t,y); tree=best=T.Tree(t,y,T.Num)
    while best.bin: best=min(best.yes,best.no,key=lambda t:t.here.mu)
    sd=(tree.here.m2/max(1,tree.here.n-1))**.5
    for i,z in zip(q["todo"],q["near"]):
      y1=lambda r:ys[min(z,key=lambda j:dist(R[j],r))]
      new=plan(R[i]); l=leaf(tree,R[i]); g=100*(y1(R[i])-y1(new))/unit; c=sum(new[a]!=R[i][a] for a in tbl.x); d=l.here.mu-best.here.mu
      if l is best: same.append(g)
      for k,skip in(("always change",False),("skip if same leaf",l is best),("skip if within .2 sd",d<=.2*sd),("skip if within .35 sd",d<=.35*sd),("skip if within .5 sd",d<=.5*sd)):
        G[k].append(0 if skip else g); C[k].append(0 if skip else c); S[k]+=skip
  return f,{k:(mean(G[k]),mean(C[k]),S[k]/len(G[k])) for k in V},(sum(same),len(same),sum(x<-1e-9 for x in same),sum(x>1e-9 for x in same))
V=("always change","skip if same leaf","skip if within .2 sd","skip if within .35 sd","skip if within .5 sd")
if __name__=="__main__":
  from multiprocessing import get_context
  with get_context("fork").Pool(7) as P: Z=P.map(job,[f for f in os.listdir(D+"/../plan/in") if f.endswith(".json")],1)
  for k in V:
    q=[z[1][k][0]-z[1]["always change"][0] for z in Z]; m=mean(q); se=(sum((x-m)**2 for x in q)/(len(q)-1)/len(q))**.5
    print("%-22s gain %5.1f | vs always %+.2f +- %.2f; better/same/worse by 1: %d/%d/%d | changes %.1f | rows skipped %.0f%%"%(k,mean(z[1][k][0] for z in Z),m,se,sum(x>1 for x in q),sum(abs(x)<=1 for x in q),sum(x<-1 for x in q),mean(z[1][k][1] for z in Z),100*mean(z[1][k][2] for z in Z)))
  s=[sum(z[2][i] for z in Z) for i in range(4)]; print("rows already in best leaf: %d; mean gain from changing them %.2f; hurt %d, helped %d"%(s[1],s[0]/s[1],s[2],s[3]))
