#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
enuf : predict numbers, predict classes, plan how to improve a row.
       Always cut the spread of y; always doubt small samples.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B enuf.py [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --bins    most bins per numeric column            = 16
  --rounds  points: passes over the bins            = 5
  --rate    points: share of error fixed per pass   = 0.1
  --few     points: doubt bins smaller than this    = 20
  --doubt   tree: doubt leaves smaller than this    = 5
  --leaf    tree: fewest rows in a leaf             = 3
  --cleaf   ditto, when classifying                 = 10
  --eps     plan: ignore gaps under eps * largest   = 0.2
  --file    csv data = ~/gits/moot/optimize/misc/auto93.csv

COMMANDS:"""
from data import *
from stats import auc

the = settings(__doc__)

# -- Tasks ----------------------------------------------------------------
# Returns row -> number: the points, plus a tree on what they got wrong.
def regress(tbl, y):
  points = Points(tbl, y)
  errors = Tree(tbl, lambda r: y(r) - points(r), Num, the.leaf)
  return lambda r: points(r) + smooth(errors, r, Num.mid)

# Returns row -> {class: score}: its points, plus half a tree's vote.
def classify(tbl, y):
  tree   = Tree(tbl, y, Sym, the.cleaf)
  points = {k: Points(tbl, lambda r: y(r) == k)
            for k in tree.here.has}
  vote = lambda r,k: smooth(tree, r,
                            lambda sym: sym.has.get(k, 0) / sym.n)
  return lambda r: {k: points[k](r) + vote(r, k) / 2
                    for k in points}

# -- Bins -----------------------------------------------------------------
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

# -- Points ---------------------------------------------------------------
# Returns row -> number: the mean, plus points for each bin holding row.
def Points(tbl, y):
  mu     = mean(y(r) for r in tbl.rows)
  error  = [y(r) - mu for r in tbl.rows]
  points = {bin: 0 for bin in xbins(tbl)}
  inside = {bin: [i for i,r in enumerate(tbl.rows)
                  if has(bin, r)] for bin in points}
  for _ in range(the.rounds):
    for bin,rows in inside.items():
      d = sum(error[i] for i in rows) / (len(rows) + the.few)
      points[bin] += the.rate * d
      for i in rows: error[i] -= the.rate * d
  return lambda r: mu + sum(points[bin] for bin in points
                            if has(bin, r))

# -- Tree -----------------------------------------------------------------
# Split on the bin that most cuts the spread of y; of = Num or Sym.
def Tree(tbl, y, of, leaf):
  ys   = [y(r) for r in tbl.rows]
  tree = o(here=adds(ys, of()), cols=tbl.cols,
           pull={}, bin=None)
  most = 1/BIG
  for at,lo,hi in xbins(tbl):
    bin = (at, *tbl.cols[at].split(lo, hi))
    yes, no = of(), of()
    for r,v in zip(tbl.rows, ys):
      add(yes if has(bin, r) else no, v)
    if min(yes.n, no.n) >= leaf:
      cut = tree.here.spread() - yes.spread() - no.spread()
      tree.pull[at] = max(cut, tree.pull.get(at, 0))
      if cut > most: most, tree.bin = cut, bin
  if tree.bin:
    yes, no = Tbl(tbl.names), Tbl(tbl.names)
    for r in tbl.rows:
      add(yes if has(tree.bin, r) else no, r)
    tree.yes = Tree(yes, y, of, leaf)
    tree.no  = Tree(no,  y, of, leaf)
  return tree

# Walk row to its leaf, mixing f of each node with the answer above.
def smooth(tree, row, f):
  v = f(tree.here)
  while tree.bin:
    tree = tree.yes if has(tree.bin, row) else tree.no
    n = tree.here.n
    v = (n * f(tree.here) + the.doubt * v) / (n + the.doubt)
  return v

# -- Plan -----------------------------------------------------------------
# A tree that predicts distance to ideal, from a few labelled rows.
def planner(names, rows):
  tbl = Tbl(names, rows)
  return Tree(tbl, lambda r: disty(tbl, r), Num, the.leaf)

# Returns a copy of row, moved towards the best leaf of a Num tree.
def plan(tree, row):
  new, root = row[:], tree
  while tree.bin:                             # 1. walk
    at     = tree.bin[0]
    better = min(tree.no, tree.yes, key=lambda t: t.here.mu)
    if has(tree.bin, new) != (better is tree.yes):
      new[at] = better.cols[at].mid()
    tree = better
  mid   = {at: tree.cols[at].mid()
           for at in root.pull if tree.cols[at].n}
  gaps  = {at: gap(root.cols[at], row[at], mid[at])
           for at in mid}
  score = {at: gaps[at] * root.pull[at] for at in mid}
  for at in mid:                              # 2. fill
    if new[at] == row[at]:
      if score[at] > the.eps * max(score.values()):
        new[at] = mid[at]
  return new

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
    branches(kid, names,
             f"{pre} {names[at]}{op.split()[lo == hi]}{show(hi)}")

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

def test_plan():
  "all plans end in the best leaf; show one, for the worst test row"
  tbl, train, test = half(the.file)
  tree = planner(tbl.names, train[:45])
  row  = max(test, key=lambda r: leaf(tree, r).here.mu)
  new  = plan(tree, row)
  branches(tree, tbl.names)
  for s,a,b in zip(tbl.names, row, new):
    if a != b: print(f"  {s} : {show(a)} to {show(b)}")
  assert all(leaf(tree, plan(tree,r)) is leaf(tree,new) for r in test)

if __name__ == "__main__": cli(the, globals())
