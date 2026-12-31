from one import *
import one, enuf1
def alt(**kw):
  def f(name):
    def learn(tbl,y):
      vars(enuf1.opts).update(DEF); vars(enuf1.opts).update(kw); g=getattr(enuf1,name)(tbl,y); return lambda rows:[g(r) for r in rows]
    return learn
  return {t:f(t) for t in TASKS}
DEF=dict(vars(enuf1.opts))
if __name__=="__main__":
  ARMS.update({"one":alt(),"one,seen":alt(seen=True),"one,swap":alt(opt="swap"),"one,few10":alt(few=10),"one,few30":alt(few=30),
   "one,10 rounds":alt(rounds=10,nums=.25,syms=.05),"one,3 rounds":alt(rounds=3,nums=.7,syms=.15),"one,nums.7":alt(nums=.7),"one,nums.3":alt(nums=.3),"one,nums1":alt(nums=1)})
  main("g4","a")
