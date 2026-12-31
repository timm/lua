from one import *
import enuf2,sys
def v(order):
  def f(name):
    def learn(tbl,y): enuf2.ORDER=order; g=getattr(enuf2,name)(tbl,y); return lambda rows:[g(r) for r in rows]
    return learn
  return {t:f(t) for t in TASKS}
ARMS.update({"biggest first":v(lambda b,i:-len(i[b])),"tree, then ranges":v(lambda b,i:(len(b),-len(i[b]) if len(b)==2 else 0))})
main("g6"+sys.argv[1],sys.argv[1])
