#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
points : predict with a table of points per bin, plus one tree.
         Both just cut the variance of y; small samples count for less.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B points.py [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --bins    bins per numeric column            = 16
  --leaf    smallest leaf, for regress         = 3
  --cleaf   smallest leaf, for classify        = 10
  --rounds  passes over the columns            = 5
  --rate    fraction of the error fixed a pass = 0.1
  --few     bins with fewer rows than this are doubted    = 20
  --doubt   ditto, for leaves; they lean on their parents = 5

COMMANDS:"""
from tree import *

vars(the).update(vars(settings(__doc__)))         # shared with tree.py

# -- Learn ----------------------------------------------------------------
# Learn points per bin. Returns row -> prediction, errors, bins, points.
def Points(tbl, y):
  mu = mean(map(y, tbl.rows))
  bs, holds = index(tbl, the.bins)
  left, rows, pts = {}, [[] for _ in bs], [0] * len(bs)
  for r in tbl.rows:
    left[id(r)] = y(r) - mu                       # lists cannot be keys
    for i in holds(r): rows[i].append(id(r))
  for _ in range(the.rounds):
    for i,rs in enumerate(rows):
      d = the.rate * sum([left[r] for r in rs]) / (len(rs) + the.few)
      pts[i] += d
      for r in rs: left[r] -= d
  return lambda r: mu + sum([pts[i] for i in holds(r)]), left, bs, pts

# Like leaf(), but each node's f is blended with its parent's.
def smooth(tree, row, f):
  v = f(tree.here)
  while tree.bin:
    tree = tree.yes if has(tree.bin, row) else tree.no
    n = tree.here.n
    v = (n * f(tree.here) + the.doubt * v) / (n + the.doubt)
  return v

# Returns row -> number: the points, then a tree on what they got wrong.
def regress(tbl, y):
  points, left, *_ = Points(tbl, y)
  tree = Tree(tbl, lambda r: left[id(r)], Num)
  return lambda r: points(r) + smooth(tree, r, lambda num: num.mu), tree

# Returns row,k -> score for class k: k's points, plus half a tree's vote.
def classify(tbl, y):
  tree   = Tree(tbl, y, Sym, the.cleaf)
  points = {k: Points(tbl, lambda r: y(r) == k)[0] for k in tree.here.has}
  return lambda r,k: k in points and points[k](r) + smooth(
    tree, r, lambda sym: .5 * sym.has.get(k, 0) / sym.n), tree

# -- Tests ----------------------------------------------------------------
def test_points():
  "the strongest bins, for distance to heaven"
  tbl = Tbl(csv(EG))
  _, _, bs, pts = Points(tbl, lambda r: disty(tbl, r))
  for d,(at,*b) in sorted(zip(pts, bs), key=lambda x: -abs(x[0]))[:8]:
    print(f"  {d:6.3f}  {tbl.cols.names[at]} : {show(b)}")
  assert len(pts) == len(bs)

def test_regress():
  "MAE beats the mean's"
  tbl, train, test = half(EG)
  y        = lambda r: disty(tbl, r)
  guess, _ = regress(train, y)
  mu       = mean(map(y, train.rows))
  err      = (mean(abs(guess(r) - y(r)) for r in test) /
              mean(abs(mu - y(r)) for r in test))
  print("  MAE / MAE(mean) =", show(err))
  assert err < 1

def test_classify():
  "AUC beats a coin toss"
  tbl, train, test = half("~/gits/moot/classify/diabetes.csv")
  y           = lambda r: r[tbl.cols.klass]
  guess, tree = classify(train, y)
  for k in sorted(tree.here.has):
    s = auc([(guess(r, k), y(r) == k) for r in test])
    print(f"  {k} AUC = {show(s)}")
    assert s > .5

if __name__ == "__main__": cli(the, globals())
