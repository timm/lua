#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
enuf : predict numbers, predict classes, plan how to improve a row.
       Bin the columns, learn what the bins say about y, weigh the
       effect of each column on a row, then apply the top effects.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B enuf.py [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --bins    most bins per numeric column            = 7
  --rounds  points: passes over the bins            = 5
  --rate    points: share of error fixed per pass   = 0.1
  --few     points: doubt bins smaller than this    = 20
  --doubt   tree: doubt leaves smaller than this    = 5
  --leaf    tree: fewest rows in a leaf             = 3
  --top     apply at least this many effects        = 5
  --part    or 1/part of the x columns, if more     = 3
  --file    csv data = ~/gits/moot/optimize/misc/auto93.csv

COMMANDS:"""
from data import *
from stats import auc
from math import ceil

the = settings(__doc__)

# -- Tasks: bin, learn, weigh, top, apply ---------------------------------
# Returns row -> number: the mean, plus the largest steps down a tree.
def regress(tbl, y):
  tree = Tree(tbl, y)
  return lambda r: total(*weighTree(tree, r), tbl.x)

# Returns row -> {class: score}: the mean, plus the largest points.
def classify(tbl, y):
  seen   = adds(map(y, tbl.rows), Sym()).has
  points = {k: Points(tbl, lambda r: y(r) == k) for k in seen}
  return lambda r: {k: total(*weighPoints(*points[k], r), tbl.x)
                    for k in points}

# A tree that predicts distance to ideal, from a few labelled rows.
def planner(names, rows):
  tbl = Tbl(names, rows)
  return Tree(tbl, lambda r: disty(tbl, r))

# -- 1. Bin ---------------------------------------------------------------
# Yield (at,lo,hi), for every bin of every x column.
def xbins(tbl):
  for at in tbl.x:
    vs = [r[at] for r in tbl.rows if r[at] != "?"]
    for lo,hi in tbl.cols[at].bins(vs, the.bins): yield at, lo, hi

# Does this bin hold this row? Unknowns are never in.
def has(bin, row):
  at, lo, hi = bin
  if row[at] == "?": return False
  return row[at] == lo if lo == hi else lo <= row[at] < hi

# -- 2. Learn (one column at a time, or several) --------------------------
# Returns the mean of y, and the points of each bin.
def Points(tbl, y):
  mu     = mean(y(r) for r in tbl.rows)
  error  = [y(r) - mu for r in tbl.rows]
  points = {bin: 0 for bin in xbins(tbl)}
  inside = {bin: [i for i,r in enumerate(tbl.rows) if has(bin,r)] 
                  for bin in points}
  for _ in range(the.rounds):
    for bin,rows in inside.items():
      d = sum(error[i] for i in rows) / (len(rows) + the.few)
      points[bin] += the.rate * d
      for i in rows: error[i] -= the.rate * d
  return mu, points

# Split on the bin that most cuts the spread of y.
def Tree(tbl, y):
  ys   = [y(r) for r in tbl.rows]
  tree = o(here=adds(ys, Num()), rows=tbl.rows, cols=tbl.cols,
           x=tbl.x, pull={}, bin=None)
  most = 1/BIG
  for at,lo,hi in xbins(tbl):
    bin = (at, *tbl.cols[at].split(lo, hi))
    yes, no = Num(), Num()
    for r,v in zip(tbl.rows, ys):
      add(yes if has(bin, r) else no, v)
    if min(yes.n, no.n) >= the.leaf:
      cut = tree.here.spread() - yes.spread() - no.spread()
      tree.pull[at] = max(cut, tree.pull.get(at, 0))
      if cut > most: most, tree.bin = cut, bin
  if tree.bin:
    yes, no = Tbl(tbl.names), Tbl(tbl.names)
    for r in tbl.rows:
      add(yes if has(tree.bin, r) else no, r)
    tree.yes = Tree(yes, y)
    tree.no  = Tree(no,  y)
  return tree

# -- 3. Weigh (the effect of each column, on one row) ---------------------
# The mean, and {column: effect}: the points of the bins that hold row.
def weighPoints(mu, points, row):
  return mu, {bin[0]: points[bin]
              for bin in points if has(bin, row)}

# The mean, and {column: effect}: how row's walk to a leaf moves the guess.
def weighTree(tree, row):
  mu = v = tree.here.mu
  effects = {}
  while tree.bin:
    at   = tree.bin[0]
    tree = tree.yes if has(tree.bin, row) else tree.no
    n    = tree.here.n
    step = (tree.here.mu - v) * n / (n + the.doubt)
    effects[at] = effects.get(at, 0) + step
    v += step
  return mu, effects

# The value of column at, seen in the tree's rows, that is nearest v.
def snap(tree, at, v):
  return min((r[at] for r in tree.rows if r[at] != "?"),
             key=lambda u: gap(tree.cols[at], u, v))

# Best leaf's middles (snapped), and {column: effect}: gaps to them.
def weighPlan(tree, row):
  best = tree
  while best.bin:
    best = min(best.no, best.yes, key=lambda t: t.here.mu)
  want = {at: snap(tree, at, best.cols[at].mid())
          for at in tree.pull if best.cols[at].n}
  return want, {at: tree.pull[at] *
                    gap(tree.cols[at], row[at], want[at])
                for at in want}

# -- 4. Top ---------------------------------------------------------------
# Columns with the largest effects, biggest first.
def top(effects, x):
  ats = sorted(effects, key=lambda at: -abs(effects[at]))
  return [at for at in ats if effects[at]][:max(the.top,
                                                ceil(len(x) / the.part))]

# -- 5. Apply (add to a guess, or set in a row) ---------------------------
# A start value, plus the largest effects.
def total(mu, effects, x):
  return mu + sum(effects[at] for at in top(effects, x))

# Returns a copy of row, with the largest gaps to the best leaf closed.
def plan(tree, row):
  want, effects = weighPlan(tree, row)
  new = row[:]
  for at in top(effects, tree.x): new[at] = want[at]
  return new

# -- Strategy (the same steps, over all the rows) -------------------------
# {column: {bin: mean effect}}, top columns only, most influential first.
def strategy(tbl, weigh):
  seen = [(r, weigh(r)[1]) for r in tbl.rows]
  size = {at: mean(abs(e.get(at, 0)) for _,e in seen) for at in tbl.x}
  out  = {at: {} for at in top(size, tbl.x)}
  for bin in xbins(tbl):
    at = bin[0]
    if at in out:
      out[at][bin] = mean(e.get(at, 0) for r,e in seen if has(bin, r))
  return out

# -- Extras ---------------------------------------------------------------
# The leaf that holds row.
def leaf(tree, row):
  while tree.bin: tree = tree.yes if has(tree.bin, row) else tree.no
  return tree

# Print the tree, one leaf per line.
def branches(tree, names, pre=""):
  if not tree.bin: return print(f"  {show(tree.here)} if{pre}")
  at, lo, hi = tree.bin
  for kid,op in (tree.yes, "< =="), (tree.no, ">= !="):
    branches(kid,names,f"{pre} {names[at]}{op.split()[lo == hi]}{show(hi)}")

# -- Tests ----------------------------------------------------------------
# One 50:50 split of a file: table, train rows, test rows.
def half(file):
  tbl = read(file); return tbl, *next(xval(tbl.rows))

def test_xbins():
  "each known value is in one bin; show the bins of one column"
  tbl = read(EG); bins = list(xbins(tbl))
  print(" ", *[show(b[1:]) for b in bins if b[0] == tbl.x[1]])
  for r in tbl.rows:
    for at in tbl.x:
      assert sum(has(b,r) for b in bins if b[0]==at) == (r[at] != "?")

def test_regress():
  "MAE beats the mean's"
  tbl, train, test = half(EG)
  y     = lambda r: disty(tbl, r)
  guess = regress(Tbl(tbl.names, train), y)
  mu    = mean(map(y, train))
  err   = (mean(abs(guess(r) - y(r)) for r in test) /
           mean(abs(mu - y(r)) for r in test))
  print("  MAE / MAE(mean) =", show(err))
  assert err < 1

def test_classify():
  "AUC beats a coin toss"
  tbl, train, test = half("~/gits/moot/classify/diabetes.csv")
  y      = lambda r: r[klass(tbl)]
  guess  = classify(Tbl(tbl.names, train), y)
  scores = [(guess(r), y(r)) for r in test]
  for k in sorted(scores[0][0]):
    s = auc([(score[k], want == k) for score,want in scores])
    print(f"  {k} AUC = {show(s)}")
    assert s > .5

def test_total():
  "with no limit, a tree's effects sum to its smoothed leaf"
  tbl, train, test = half(EG)
  tree = Tree(Tbl(tbl.names, train), lambda r: disty(tbl, r))
  mu, effects = weighTree(tree, test[0])
  print(f"  start {show(mu)}")
  for at in top(effects, tbl.x):
    print(f"  {tbl.names[at]} = {show(test[0][at])} : {show(effects[at])}")
  print(f"  total {show(total(mu, effects, tbl.x))}")
  for r in test:
    v, t = tree.here.mu, tree
    while t.bin:
      t = t.yes if has(t.bin, r) else t.no
      v = (t.here.n*t.here.mu + the.doubt*v) / (t.here.n + the.doubt)
    mu, effects = weighTree(tree, r)
    assert abs(mu + sum(effects.values()) - v) < 1e-9

def test_plan():
  "plans are short, and lead to better leaves; show the worst test row"
  tbl, train, test = half(the.file)
  tree = planner(tbl.names, train[:50])
  mu   = lambda r: leaf(tree, r).here.mu
  row  = max(test, key=mu)
  new  = plan(tree, row)
  branches(tree, tbl.names)
  for at in top(weighPlan(tree, row)[1], tbl.x):
    print(f"  {tbl.names[at]} : {show(row[at])} to {show(new[at])}")
  print(f"  from {show(mu(row))} to {show(mu(new))}")
  assert mean(mu(plan(tree, r)) for r in test) < mean(map(mu, test))
  for at in tbl.x:
    seen = {r[at] for r in train[:50]}
    assert all(plan(tree, r)[at] in seen | {r[at]} for r in test)

def test_strategy():
  "a few columns, the same for all rows, still beat the mean; show them"
  tbl, train, test = half(EG)
  tbl1  = Tbl(tbl.names, train)
  y     = lambda r: disty(tbl, r)
  tree  = Tree(tbl1, y)
  most  = strategy(tbl1, lambda r: weighTree(tree, r))
  for at,bins in most.items():
    lo, hi = min(bins, key=bins.get), max(bins, key=bins.get)
    print(f"  {tbl.names[at]} : {show(bins[lo])} in {show(lo[1:])},",
          f"{show(bins[hi])} in {show(hi[1:])}")
  def guess(r):
    mu, effects = weighTree(tree, r)
    return mu + sum(effects.get(at, 0) for at in most)
  mu = mean(map(y, train))
  assert len(most) <= max(the.top, ceil(len(tbl.x) / the.part))
  assert (sum(abs(guess(r) - y(r)) for r in test) <
          sum(abs(mu - y(r)) for r in test))

if __name__ == "__main__": cli(the, globals())
