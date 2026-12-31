import one; from one import *
for src in ("tree+cols","cols","quant","tree+quant"):
  for rate,rounds in ((.1,5),(.1,20),(.3,5),(.5,5)):
    for few in (5,20): add(src,rate,rounds,few)
main("g1","a")
