# The worked example in the paper (code4.tex): one car, three tasks.
# Run: python3 -B example.py
import sys,os,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../.."); import y as T
names,*R=T.csv(T.the.file); random.seed(1); ix=names.index
car=[r for r in R if r[ix("Clndrs")]==8 and r[ix("Volume")]==318 and r[ix("Model")]==73][0]
rest=[r for r in R if r is not car]; random.shuffle(rest); print(names,car)
print("\nregress, %d cars"%len(rest)); t=T.Tbl([names,*rest]); y=T.yfun(t); why=T.regressor(t,y)(car); T.tactics(t,car,*why); print("actual %.1f"%y(car))
print("\nclassify, %d cars"%len(rest)); n2=tuple("origin!" if s=="origin" else s+"X" if s[-1] in "+-" else s for s in names)
t=T.Tbl([n2,*rest]); y=T.klass(t); tree=T.Tree(t,y,T.Sym); bs=list(T.bins(tree)); held=[b for b in bs if T.has(b,car)]; W=T.classifier(t,y)(car)
for k,why in W.items():
  st=T.steps(tree,car,k); p=T.Points(t.rows,lambda r:y(r)==k,bs)
  print("class",k,"start %.1f"%(100*why[0]),"total %.1f"%(100*T.total(*why)))
  for at,e in why[1].items(): print("   %-8s half steps %+6.1f points %+6.1f effect %+6.1f"%(n2[at],50*st.get(at,0),100*sum(p[b] for b in held if b[0]==at),100*e))
print("actual",y(car))
print("\noptimize, 50 cars"); f=T.Tbl([names,*rest[:50]]); y=T.yfun(f); tree=T.Tree(f,y,T.Num); S=tree.here.spread(); why=T.optimizer(f,y)(car)
for at,(e,w) in why.items(): g=tree.seen[at][0]; print("   %-8s now %s want %s gain %.1f%% gap %.2f effect %.1f"%(names[at],car[at],w,100*g/S,e/g,100*e/S))
new=tuple(T.optimize(f,y)(car)); 
def leaf(r):
  t=tree
  while t.bin: t=t.yes if T.has(t.bin,r) else t.no
  return t.here.mu
print("leaf mean",round(leaf(car),1),"->",round(leaf(new),1)); near=min(rest[50:],key=lambda r:sum(f.cols[a].gap(r[a],new[a])**2 for a in f.x)); print("nearest real car to the plan, not among the 50:",near,"y %.1f"%y(near),"| our car y %.1f"%y(car))
