from one import *
Q="tree+quant"
for rate,rounds,few in ((.1,1,20),(.1,3,20),(.1,5,20),(.1,5,5),(.1,10,20),(.2,5,20),(.3,3,20),(.03,5,20),(.1,5,40)): add(Q,rate,rounds,few,mode="st")
for rate,rounds,few in ((.1,5,1),(.1,5,4),(.3,5,1),(.3,5,2),(.3,5,4),(.5,5,4),(.3,5,8)): add(Q,rate,rounds,few,mode="js")
for rate,rounds,few in ((.1,5,2),(.1,5,4),(.1,3,4),(.3,3,4)): add(Q,rate,rounds,few,mode="js+st")
add("tree+cols",.1,5,20,mode="st"); add("quant",.1,5,20,mode="st"); add("tree",.1,5,20,mode="st"); add("tree",1,1,5)
main("g3","a")
