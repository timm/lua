#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
enuf_eg : test enuf. Also, tools to judge learners: splits, statistics.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B enuf_eg.py [OPTIONS] [COMMANDS]  (read left to right)

OPTIONS (as well as those of enuf.py):
  --cliff   small effect, for Cliff's delta       = 0.195
  --conf    95% confidence, Kolmogorov-Smirnov    = 1.36

COMMANDS:"""
import random, sys
import enuf
from enuf import *

vars(the).update(vars(settings(__doc__)))
EG = "~/gits/moot/optimize/misc/auto93.csv"      # a small example file

# -- Search ---------------------------------------------------------------
# True if x <= y; pass as `lt` to make `bisect` find the rightmost place.
def le(x, y): return x <= y

# Leftmost place in sorted `a` to insert x (rightmost, if lt=le).
def bisect(a, x, key=lambda z: z, lt=lambda x, y: x < y):
  lo, hi = 0, len(a)
  while lo < hi:
    mid = (lo + hi) // 2
    lo, hi = (mid + 1, hi) if lt(key(a[mid]), x) else (lo, mid)
  return lo

# -- Experiments ----------------------------------------------------------
# A shuffled copy of xs; xs itself is left alone.
def shuffle(xs): return random.sample(xs, len(xs))

# Iterate over (train,test) for each of `ways` folds, `repeats` times.
def xval(rows, repeats=5, ways=2):
  for seed in range(repeats):
    random.seed(seed); rows = shuffle(rows)
    for way in range(ways):
      yield ([r for n,r in enumerate(rows) if n % ways != way],
             rows[way::ways])

# One 50:50 split of a file: table, train rows, test rows.
def half(file):
  tbl = read(file); return tbl, *next(xval(tbl.rows))

# -- Same -----------------------------------------------------------------
# Number of items in sorted xs below v, plus number at or below v.
def below(xs, v): return bisect(xs, v) + bisect(xs, v, lt=le)

# Cliff's delta, 0..1: how one-sided are x,y pairs? Needs sorted lists.
def cliffs(xs, ys):
  return abs(sum(below(ys, x) - len(ys) for x in xs)) / len(xs) / len(ys)

# Kolmogorov-Smirnov: largest gap between the cdfs of two sorted lists.
def ks(xs, ys):
  n, m = len(xs), len(ys)
  return max(abs(bisect(xs, v, lt=le) / n - bisect(ys, v, lt=le) / m)
             for v in xs + ys) / ((n + m) / (n * m)) ** .5

# True if the difference is small (cliffs) or not significant (ks).
def same(xs, ys, cliff=None, conf=None):
  xs, ys = sorted(xs), sorted(ys)
  return cliffs(xs, ys) <= (cliff or the.cliff) or \
         ks(xs, ys)     <= (conf  or the.conf)

# -- Rank -----------------------------------------------------------------
# {name:rank} for {name:numbers}; 1 = lowest median; `same` lists tie.
def rank(d, cliff=None, conf=None):
  out, pool, r = {}, [], 1
  for k in sorted(d, key=lambda k: (sorted(d[k])[len(d[k]) // 2], k)):
    if pool and not same(pool, d[k], cliff, conf): r, pool = r + 1, []
    pool += d[k]; out[k] = r
  return out

# Chance a wanted item outscores an unwanted; list of (score, wanted).
def auc(xs):
  yes = [s for s,want in xs if want]
  no  = sorted(s for s,want in xs if not want)             # ties: half
  return sum(below(no, s) for s in yes) / (2*len(yes)*len(no) + 1e-32)

# -- Control --------------------------------------------------------------
# --x runs test_x (--all: each); --key value sets the.key; -h.
def cli():
  eg = {k[5:]: f for k,f in globals().items() if k[:5] == "test_"}
  todo = sys.argv[1:] or ["-h"]
  while todo:
    k = todo.pop(0).lstrip("-")
    if k == "h":
      print(enuf.__doc__ + __doc__)
      for name,f in eg.items(): print(f"  --{name:9} {f.__doc__}")
    elif k == "all":
      for name,f in eg.items():
        print("\n# " + name); f()
    elif k in eg: eg[k]()
    elif type(vars(the).get(k)) is bool: vars(the)[k] ^= True
    elif k in vars(the) and todo: vars(the)[k] = coerce(todo.pop(0))
    else: sys.exit(f"unknown {k} (try -h)")

# -- Tests: library -------------------------------------------------------
def test_coerce():
  "strings become numbers, bools, or stripped"
  got = [coerce(s) for s in ("1", "2.5", "True", " a ", "?")]
  print(" ", show(got))
  assert got == [1, 2.5, True, "a", "?"] and coerce("False") is False

def test_csv():
  "csv numbers arrive as numbers"
  rows = list(csv(EG))
  for row in rows[:3]: print(" ", show(row))
  assert len(rows) == 399 and type(rows[1][0]) is int

def test_shuffle():
  "same items; the original is unmoved"
  random.seed(1)
  xs = list(range(10)); ys = shuffle(xs)
  print(" ", show(xs)); print(" ", show(ys))
  assert xs == list(range(10)) == sorted(ys) and ys != xs

def test_xval():
  "near-halves that hold every row once"
  xs = list(range(21)); folds = list(xval(xs))
  for train,test in folds:
    assert abs(len(train) - len(test)) <= 1 and sorted(train+test) == xs
  for train,test in folds[:4]:
    print(f"  train {len(train)}  test {len(test)}  {show(test)}")
  assert len(folds) == 10

def test_settings():
  "'  --key  text = default' is a setting"
  the = settings("demo: a help string with two settings"
                 "\n  --bins   how many bins   = 5"
                 "\n  --file   where to look   = a.csv")
  print(" ", show(the))
  assert the.bins == 5 and the.file == "a.csv"

# -- Tests: data ----------------------------------------------------------
def test_num():
  "mean and sd match the textbook answer"
  num = adds([2,4,4,4,5,5,7,9], Num())
  print(" ", show(num))
  assert num.n == 8 and round(num.mu,3) == 5 and round(sd(num),3) == 2.138

def test_sym():
  "a Sym counts its symbols; '?' is skipped"
  sym = adds("aaab?", Sym())
  print(" ", show(sym.has))
  assert sym.has == dict(a=3, b=1) and sym.mid() == "a"

def test_tbl():
  "names say which columns are x, or y goals"
  tbl = read(EG)
  print("  x", *[tbl.names[at] for at in tbl.x])
  print("  y", *[tbl.names[at] for at in tbl.y])
  assert len(tbl.rows) == 398 and len(tbl.x) == 4
  assert tbl.y == {5:0, 6:1, 7:1}

def test_disty():
  "show rows nearest, furthest from ideal"
  tbl = read(EG); d = lambda r: disty(tbl, r)
  rows = sorted(tbl.rows, key=d)
  for r in rows[:2] + rows[-2:]: print(" ", show(d(r)), show(r))
  assert 0 <= d(rows[0]) < d(rows[-1]) <= 1

# -- Tests: statistics ----------------------------------------------------
# List of n random normals.
def normals(n, mu, sd): return [random.gauss(mu, sd) for _ in range(n)]

def test_same():
  "same as a noisy copy; not a shifted one"
  random.seed(1)
  a = normals(50, 10, 2)
  near, far = [x + random.gauss(0, .1) for x in a], [x + 3 for x in a]
  print("  near", same(a, near), " far", same(a, far))
  assert same(a, a) and same(a, near) and not same(a, far)

def test_rank():
  "four treatments, two of them alike: three ranks"
  random.seed(1)
  d = dict(a=normals(50,10,1), b=normals(50,10.1,1),
           c=normals(50,15,1), d=normals(50,20,1))
  print(" ", show(rank(d)))
  assert rank(d) == dict(a=1, b=1, c=2, d=3)

def test_auc():
  "perfect ranking = 1, reversed = 0, ties = .5"
  xs = [(s, s > 5) for s in range(10)]
  print(" ", auc(xs))
  assert auc(xs) == 1 and auc([(-s, want) for s,want in xs]) == 0
  assert auc([(1, want) for _,want in xs]) == .5

# -- Tests: enuf ----------------------------------------------------------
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

if __name__ == "__main__": cli()
