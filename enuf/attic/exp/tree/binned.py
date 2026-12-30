# y.py's tree: try every cut, or just the edges of a few equal-frequency bins?
# Design data only. Run: pypy3 -B binned.py > binned.tsv; python3 binned.py sum
import sys,os; ARG=sys.argv[1:]; sys.argv=["x"]; D=os.path.dirname(os.path.abspath(__file__))
exec(open(D+"/three.py").read().split("if sys.argv[1:]==")[0])
def setbins(n):
  if not n: T.Num.cut=EVERY; return
  def cut(i,xys,of):
    xys,yes=sorted(xys,key=lambda xy:xy[0]),of(); step=max(1,len(xys)//n)
    ok=set([x for x,_ in xys[::step]][:n])
    for m,(x,y) in enumerate(xys):
      if m and x!=xys[m-1][0] and x in ok: yield yes,-T.BIG,x
      yes.add(y)
  T.Num.cut=cut
def go2(j):
  out=[]
  for n in(0,7,16):
    setbins(n)
    for l in go(j).split("\n"):
      w=l.split("\t")
      if w[0]=="ERR": out.append(l)
      elif w[2]=="y": w[2]="every cut" if not n else "%d bins"%n; out.append("\t".join(w))
      elif w[2]=="frozen" and not n: out.append(l)
  return "\n".join(out)
if ARG==["sum"]:
  from statistics import mean,median; d={}
  for l in open(D+"/binned.tsv"):
    w=l.rstrip("\n").split("\t")
    if w[0]=="ERR": print(l[:300]); continue
    d.setdefault(w[0],{}).setdefault(w[1],{})[w[2]]=tuple(map(float,w[3:]))
  for t,fs in d.items():
    print(t,len(fs),"sets")
    for k in("frozen","every cut","16 bins","7 bins"):
      s=""
      for b in("every cut","frozen"):
        q=[v[k][0]-v[b][0] for v in fs.values()]; s+=" | vs %s %+.2f +- %.2f, %d/%d/%d"%(b,mean(q),(sum((x-mean(q))**2 for x in q)/(len(q)-1)/len(q))**.5,sum(x>1 for x in q),sum(abs(x)<=1 for x in q),sum(x<-1 for x in q))
      print("  %-10s %5.1f%s | secs %.3f"%(k,mean(v[k][0] for v in fs.values()),s,mean(v[k][1] for v in fs.values())))
elif __name__=="__main__":
  from multiprocessing import get_context
  load(); EVERY=T.Num.cut; J=[f for f in os.listdir(D+"/../plan/in") if f.endswith(".json")]+open(D+"/../one/todo.txt").read().split()
  with get_context("fork").Pool(7) as P:
    for s in P.imap_unordered(go2,J): print(s,flush=True)
