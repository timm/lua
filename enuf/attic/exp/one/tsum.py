from lib4 import *
N="luajit pypy3 python3 lua".split(); D={}
for n in N:
  for l in open("tt."+n):
    w=l.split(); D.setdefault((w[0],n),{})[w[1]]=float(w[3 if n[:3]=="lua" else 2])
  for l in open("../plan/tt."+n):
    w=l.split(); D.setdefault(("optimize",n),{})[w[0]]=float(w[1])
for t in("classify","regress","optimize"):
  K=D[t,"luajit"].keys(); assert all(D[t,n].keys()==K for n in N)
  if t!="optimize":
    S=[match(f,D[t,"luajit"]) for f in (CLS if t=="classify" else REG)["sets"]]
  else: S=list(K)
  b=sum(D[t,"luajit"][k] for k in S)
  for n in N: x=[D[t,n][k] for k in S]; print("%-9s %-8s sets %d mean %.3f median %.3f max %.2f total %.1f  x%.1f"%(t,n,len(x),st.mean(x),st.median(x),max(x),sum(x),sum(x)/b))
