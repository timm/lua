from one import *
import one
Q="tree+quant"
for order in ("tc","ct"):
  for rate,rounds,few in ((.3,3,20),(.3,5,20),(.5,2,20),(.5,3,20),(.5,5,40),(1,1,20),(1,2,20),(.3,5,40)):
    add(Q,rate,rounds,few,order=order)
for leaf in (5,10,20):
  for order in ("tc","ct"): add(Q,.3,5,20,order=order,leaf=leaf)
for src in ("quant",Q):
  add(src,.3,5,20,opt1="swap"); add(src,.5,5,20,opt1="swap",order="ct")
main("g2","a")
