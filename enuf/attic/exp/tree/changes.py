# How many changes do y.py's plans make? Run: pypy3 -B changes.py
import sys,os,json; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+"/../../.."); import y as T
from statistics import median,mean
def go(file,F,key):
  names,*R=T.csv(file); C=[]; G=[]; W=[]
  for q in F:
    t=T.Tbl([names,*[R[i] for i in key(q)]]); y=T.yfun(t); why=T.optimizer(t,y); tree=T.Tree(t,y,T.Num); full=1
    for i in q["todo"]: C.append(len(why(R[i])))
    G.append(len(tree.seen))
  return len(t.x),C,mean(G)
A=[]; 
for f in sorted(os.listdir(D+"/../plan/in")):
  if f.endswith(".json"): A.append(("design",)+go(open(D+"/../plan/in/"+f[:-5]+".txt").readline().strip(),json.load(open(D+"/../plan/in/"+f)),lambda q:q["train"][:50]))
H=D+"/../holdout/"
for l in open(H+"final/list.tsv"):
  w=l.split("\t")
  if w[0]=="opt": A.append(("holdout",)+go(H+"final/opt/"+w[2]+".csv",json.load(open(H+"run_list/in/"+w[2]+".json")),lambda q:q["rnd"]))
P=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))]
for k in("design","holdout","all"):
  B=[a for a in A if k in("all",a[0])]; m=[median(a[2]) for a in B]; r=[c for a in B for c in a[2]]; s=[100*median(a[2])/a[1] for a in B]
  print(k,len(B),"sets; inputs: median",median(a[1] for a in B),"max",max(a[1] for a in B),"| changes per row, median of each set: p25 %.0f p50 %.0f p75 %.0f p90 %.0f max %.0f"%(P(m,.25),median(m),P(m,.75),P(m,.9),max(m)),"| as %% of inputs: median %.0f"%median(s),"| rows: n %d, with <=5 changes %.0f%%, none %.1f%%, mean %.1f"%(len(r),100*mean(c<=5 for c in r),100*mean(c==0 for c in r),mean(r)),"| sets with median<=5: %.0f%%"%(100*mean(x<=5 for x in m)),"| cols with gain, mean share %.0f%%"%(100*mean(a[3]/a[1] for a in B)))
