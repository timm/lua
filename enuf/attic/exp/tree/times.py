# Seconds for one fold (learn + predict, or learn + plan 100 rows); loading
# data excluded. y.py: pypy3, fresh process per set. Rivals: saved runs.
# Run: pypy3 -B times.py > times.tsv; then: python3 times.py sum
import sys,os,json,time; ARG=sys.argv[1:]; sys.argv=["x"]; D=os.path.dirname(os.path.abspath(__file__))
exec(open(D+"/three.py").read().split("if sys.argv[1:]==")[0])
def one(j):
  if j.endswith(".json"):
    file=open(D+"/../plan/in/"+j.replace(".json",".txt")).readline().strip(); names,*R=T.csv(file); q=json.load(open(D+"/../plan/in/"+j))[0]
    tr=[R[i] for i in q["train"][:50]]; te=[R[i] for i in q["todo"]]; t0=time.time()
    t=T.Tbl([names,*tr]); p=T.optimize(t,T.yfun(t)); [p(r) for r in te]; task="optimize"
  else:
    L=open(D+"/../one/folds4k/"+j).read().split("\n"); task,file,at=L[0],L[1],int(L[2])-1; names,*R=T.csv(file)
    _,tr,te=[l for l in L[3:] if l.strip()][0].split("\t"); tr,te=[[R[int(i)-1] for i in s.split()] for s in(tr,te)]
    if at>=0: y=lambda r:r[at]
    else: y=T.yfun(T.Tbl([names,*tr]))
    t0=time.time(); g=(T.classify if task=="classify" else T.regress)(T.Tbl([names,*tr]),y); [g(r) for r in te]
  return "%s\t%s\t%d\t%.5f"%(task,file.split("moot/")[1],len(tr),time.time()-t0)
if ARG==["sum"]:
  from statistics import median,mean; X=os.path.expanduser("~/gh/enuf-dev/etc/exp/out4k/"); N={}
  for l in open(os.getenv("TSV") or D+"/times.tsv"): w=l.split("\t"); N.setdefault(w[0],{})[os.path.basename(w[1])]=float(w[3])
  js=lambda f:[json.loads(l) for l in open(X+f) if l[0]=="{"]
  for t,s in(("regress","reg"),("classify","cls"),("optimize","opt")):
    if s=="opt": V={k:{r["file"]:r[k+"_secs"]/10 for r in js("opt.out") if r.get(k+"_secs") is not None} for k in("LightGBM","TabICL")}
    else: V={k:{r["file"]:r[a] for r in js("times_%s_%s.out"%(a,s))[1:] if a in r} for k,a in(("LightGBM","lgbm"),("TabICL","tabicl"))}  # [1:] = skip start-up
    if t!="optimize":                  # rivals may name a file as dir/file
      N[t]={}
      for l in open(os.getenv("TSV") or D+"/times.tsv"):
        w=l.split("\t")
        if w[0]==t:
          k=[k for k in V["TabICL"] if w[1]==k or w[1].endswith("/"+k)]
          if len(k)==1: N[t][k[0]]=float(w[3])
          else: print("  no match:",w[1],k)
    F=sorted(set(N[t])&set(V["LightGBM"])&set(V["TabICL"])); V["y.py"]={f:N[t][f] for f in F}
    print(t,len(F),"sets")
    for k in("y.py","LightGBM","TabICL"):
      v=[V[k][f] for f in F]; r=[V[k][f]/V["y.py"][f] for f in F]
      print("  %-9s secs/fold median %.3f mean %.3f max %.1f total %.0f | / y.py: median %.1f, min %.2f, max %.0f; slower than y.py on %d"%(k,median(v),mean(v),max(v),sum(v),median(r),min(r),max(r),sum(x>1 for x in r)), "slowest:",max(F,key=lambda f:V[k][f]))
elif __name__=="__main__":
  from multiprocessing import get_context
  load(); J=sorted(f for f in os.listdir(D+"/../plan/in") if f.endswith(".json"))+open(D+"/../one/todo.txt").read().split()
  with get_context("fork").Pool(1,maxtasksperchild=1) as P:
    for s in P.imap(one,J,1): print(s,flush=True)
