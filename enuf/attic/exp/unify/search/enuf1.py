# enuf1.py: one rule for all tasks. EXPERIMENT; not the frozen ENUF.
# A bin is a set of rows: a range of one column, or a node of a tree.
# Every bin gets a score: the share of its rows' errors that it can fix.
from enuf import *
import enuf
opts = o(nums=.5, syms=.1, rounds=5, few=20, opt="leaf", edges="local", seen=False)

def ranges(tbl):               # up to BINS ranges, per column
  for at in tbl.x:
    vs = [r[at] for r in tbl.rows if r[at] != "?"]
    if type(tbl.cols[at]) is Sym: yield from ((at,v,v) for v in dict.fromkeys(vs))
    elif vs:
      vs   = sorted(vs)
      size = max(1, len(vs) // the.bins)
      vs   = [-BIG, *sorted(set(vs[::size][:the.bins]))[1:], BIG]
      yield from ((at,lo,hi) for lo,hi in zip(vs, vs[1:]))

def contains(m, row):          # all the bins of this row
  yield from (b for b in m.ranges if has(b, row))
  t = m.tree
  while t.bin:
    at, yes = t.bin[0], has(t.bin, row)
    t = t.yes if yes else t.no
    yield at, id(t)

def Model(tbl, y, of):         # {class: {bin: score}}
  m = o(tbl=tbl, ranges=list(ranges(tbl)), tree=Tree(tbl, y, of), scores={})
  m.tree.keep = 1
  inside = {}
  for n,r in enumerate(tbl.rows):
    for b in contains(m, r): inside.setdefault(b, []).append(n)
  inside = dict(sorted(inside.items(), key=lambda kv: (len(kv[0]) == 3, -len(kv[1]) if len(kv[0]) == 2 else 0)))
  rate = opts.nums if of is Num else opts.syms
  for k in m.tree.here.has if of is Sym else [None]:
    y1  = y if k is None else lambda r: y(r) == k
    mu  = m.tree.here.mean(k)
    error, out = [y1(r) - mu for r in tbl.rows], dict.fromkeys(inside, 0)
    for _ in range(opts.rounds):
      for b,ns in inside.items():
        d = rate * sum(error[n] for n in ns) / (len(ns) + opts.few)
        out[b] += d
        for n in ns: error[n] -= d
    m.scores[k] = out
  return m

def scores(m, row, k=None):    # {column: score}
  out = {}
  for b in contains(m, row): out[b[0]] = out.get(b[0], 0) + m.scores[k].get(b, 0)
  return out

def regress(tbl, y):
  m = Model(tbl, y, Num)
  return lambda row: total(m.tree.here.mu, top(m.tree, scores(m, row)))

def classify(tbl, y):
  m = Model(tbl, y, Sym)
  return lambda row: {k: total(m.tree.here.mean(k), top(m.tree, scores(m, row, k)))
                      for k in m.scores}

def optimize(tbl, y):
  m = Model(tbl, y, Num); best = m.tree
  while best.bin: best = min(best.yes, best.no, key=lambda t: t.here.mu)
  mid  = {at: snap(tbl, at, best.tbl.cols[at].mid()) for at in (m.tree.seen if opts.seen else tbl.x) if best.tbl.cols[at].n}
  if opts.opt == "swap":       # each column's best range, not the best leaf
    lo = {}
    for b in m.ranges:
      s = m.scores[None].get(b, 0); at = b[0]
      if s < lo.get(at, (0,))[0]:
        vs = sorted(r[at] for r in tbl.rows if has(b, r))
        if len(vs) >= the.leaf: lo[at] = s, vs[len(vs)//2]
    mid = {at: v for at,(_,v) in lo.items()}
  want = scores(m, [mid.get(at, "?") for at in range(len(tbl.names))])
  def plan(row):
    s   = scores(m, row)
    new = top(m.tree, {at: max(0, s.get(at,0) - want.get(at,0)) for at in mid if row[at] != mid[at]})
    return [mid[at] if at in new else v for at,v in enumerate(row)]
  return plan
