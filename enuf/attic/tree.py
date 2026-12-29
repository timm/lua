#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
tree : one tree for three tasks. Always split to cut the variance of y;
       only y changes (a class, a number, or distance to heaven).
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B tree.py [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --bins   cuts to try, per numeric column  = 16
  --leaf   smallest leaf                    = 3
  --eps    plans skip gaps under eps * max  = 0.2
  --file   csv data = ~/gits/moot/optimize/misc/auto93.csv

COMMANDS:"""
from data import *
from stats import auc

the = settings(__doc__)

# -- Learn ----------------------------------------------------------------
# Does this bin hold this row?
def has(bin, row): return within(row[bin[0]], bin[1], bin[2])

# Split rows on the bin that most cuts the spread of y; of = Num or Sym.
# Here, pull[at] is the most that any one split on `at` cuts that spread.
def Tree(tbl, y, of, small=None):
  small = small or the.leaf
  it = o(here=adds(map(y, tbl.rows), of()), cols=tbl.cols.all, bin=None,
         pull={})
  lo = it.here.spread() - 1e-9
  for at,b,c in xbins(tbl, the.bins) if it.here.n >= 2*small else []:
    bin = at, (b if b == c else -BIG), c
    yes, no = of(), of()
    for r in tbl.rows: add(yes if has(bin, r) else no, y(r))
    if min(yes.n, no.n) >= small:
      s = yes.spread() + no.spread()
      it.pull[at] = max(it.pull.get(at, 0), it.here.spread() - s)
      if s < lo: lo, it.bin = s, bin
  if it.bin:
    it.yes, it.no = [
      Tree(clone(tbl, [r for r in tbl.rows if has(it.bin, r) == want]),
           y, of, small) for want in (True, False)]
  return it

# The y summary (a Num or a Sym) of the leaf that holds row.
def leaf(tree, row):
  while tree.bin: tree = tree.yes if has(tree.bin, row) else tree.no
  return tree.here

# Copy row; walk to the best leaf, moving to the middle of each better
# half; then close the other gaps to that leaf, if they matter to y.
def plan(tree, row):
  new, root = row[:], tree
  while tree.bin:
    at  = tree.bin[0]
    kid = min(tree.no, tree.yes, key=lambda t: t.here.mu)
    if has(tree.bin, new) != (kid is tree.yes):
      new[at] = kid.cols[at].mid()
    tree = kid
  mid   = {at: tree.cols[at].mid() for at in root.pull if tree.cols[at].n}
  score = {at: root.pull[at] * gap(root.cols[at], row[at], m)
           for at,m in mid.items()}
  for at,s in score.items():
    if new[at] == row[at] and s > the.eps * max(score.values()):
      new[at] = mid[at]
  return new

# Print the tree, one leaf per line.
def branches(tree, tbl, pre=""):
  if not tree.bin: return print(f"  {show(tree.here)} if{pre}")
  at, lo, hi = tree.bin
  for kid,op in (tree.yes, "< =="), (tree.no, ">= !="):
    branches(kid, tbl,
             f"{pre} {tbl.cols.names[at]}{op.split()[lo == hi]}{show(hi)}")

# Label 45 train rows; check the tree's top 5 test rows; win of the best.
def optimize(tbl, wins, train, test):
  train = clone(tbl, train[:45])
  tree  = Tree(train, lambda r: disty(train, r), Num)
  test  = sorted(test, key=lambda r: leaf(tree, r).mu)
  return max(map(wins, test[:5])), tree

# -- Tests ----------------------------------------------------------------
# One 50:50 split of a file; table, train table, test rows.
def half(file):
  tbl = Tbl(csv(file)); train, test = next(xval(tbl.rows))
  return tbl, clone(tbl, train), test

def test_regress():
  "MAE beats the mean's"
  tbl, train, test = half(EG)
  y    = lambda r: disty(tbl, r)
  tree = Tree(train, y, Num)
  mu   = mean(map(y, train.rows))
  err  = (mean(abs(leaf(tree, r).mu - y(r)) for r in test) /
          mean(abs(mu - y(r)) for r in test))
  print("  MAE / MAE(mean) =", show(err))
  assert err < 1

def test_classify():
  "AUC beats a coin toss"
  tbl, train, test = half("~/gits/moot/classify/diabetes.csv")
  y    = lambda r: r[tbl.cols.klass]
  tree = Tree(train, y, Sym)
  for k in sorted(tree.here.has):
    s = auc([(it.has.get(k, 0) / it.n, y(r) == k)
             for r in test for it in [leaf(tree, r)]])
    print(f"  {k} AUC = {show(s)}")
    assert s > .5

def test_optimize():
  "one split: the tree, and its win"
  tbl, train, test = half(the.file)
  best, tree = optimize(tbl, win(tbl), train.rows, test)
  branches(tree, tbl)
  print("  win =", show(best))
  assert best > 50

def test_plan():
  "all plans must end in one leaf"
  tbl, train, test = half(the.file)
  train = clone(tbl, train.rows[:45])
  tree  = Tree(train, lambda r: disty(train, r), Num)
  row   = max(test, key=lambda r: leaf(tree, r).mu)
  new   = plan(tree, row)
  for s,a,b in zip(tbl.cols.names, row, new):
    if a != b: print(f"  {s} : {show(a)} to {show(b)}")
  assert all(leaf(tree, plan(tree, r)) is leaf(tree, new) for r in test)

def test_wins():
  "just one number: mean win, 5x2 cross-val"
  tbl = Tbl(csv(the.file)); wins = win(tbl)
  print(round(mean(optimize(tbl, wins, *tt)[0] for tt in xval(tbl.rows))))

if __name__ == "__main__": cli(the, globals())
