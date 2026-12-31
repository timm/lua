from g4 import *
ARMS.update({"one":alt(),"one, 1 rate (.3)":alt(nums=.3,syms=.3)})
main("g5","b")
a=[r for r in saved("results/g4.tsv") if r[4] in("now","one")]; b=[r for r in saved("results/g5.tsv") if r[4] in("now","one")]
al=a+b; keys={tuple(r[:4]) for r in al}
R=[r for r in saved("etc/rivals.tsv") if tuple(r[:4]) in keys]
print("\nALL DESIGN DATA, with rivals"); report([tuple(r) for r in al]+[tuple(r) for r in R])
g={}
for r in al: g.setdefault((r[1],r[2],r[3]),{})[r[4]]=r[5]
for t in TASKS:
  d=sorted(v["one"]-v["now"] for k,v in g.items() if k[0]==t); n=len(d)
  print(t,n,"one-now percentiles 10,25,50,75,90:",*[f"{d[n*p//100]:.1f}" for p in(10,25,50,75,90)],"wins>1:",sum(x>1 for x in d),"losses>1:",sum(x<-1 for x in d))
