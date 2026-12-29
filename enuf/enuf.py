#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
enuf : predict numbers, predict classes, plan how to improve a row.
       Bin the columns, learn what the bins say about y, weigh the
       effect of each column on a row, then apply the top effects.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B enuf_eg.py [OPTIONS] [COMMANDS]  (read left to right)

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
"""
import os, re
from math import ceil, exp
from types import SimpleNamespace as o

BIG = 1E32                                # bigger than any number

# -- Text to data ---------------------------------------------------------
# String to number or bool, if it looks like one; else stripped.
def coerce(s):
  for f in (int, float):
    try: return f(s)
    except ValueError: pass
  s = s.strip()
  return {"True": True, "False": False}.get(s, s)

# Expand a leading ~.
path = os.path.expanduser

# Iterate over the non-blank lines of file f, as lists of coerced cells.
def csv(f):
  with open(path(f), encoding="utf-8") as fp:
    for line in fp:
      if line.strip(): yield [coerce(s) for s in line.split(",")]

# -- Data to text ---------------------------------------------------------
# Anything to string; floats get two decimals.
def show(x):
  if type(x) is float: return f"{round(x, 2):g}"
  if type(x) in (list, tuple): return "{"+" ".join(map(show, x))+"}"
  if hasattr(x, "__dict__"): x = vars(x)
  if type(x) is not dict: return str(x)
  return "{"+" ".join(sorted(f":{k} {show(v)}" for k,v in x.items()))+"}"

# -- Settings -------------------------------------------------------------
# Settings, from the '  --key  text = default' lines of a help string.
def settings(doc):
  return o(**{k: coerce(v) for k,v in
              re.findall(r"\n  --(\w+)[^=\n]*=\s*(\S+)", doc)})

the = settings(__doc__)

# -- Columns --------------------------------------------------------------
# Sym and Num share their methods, so no other code forks on type.
# Symbols: how often each was seen.
class Sym:
  def __init__(it)   : it.n, it.has = 0, {}
  def add(it,v)      : it.n += 1; it.has[v] = 1 + it.has.get(v, 0)
  def mid(it)        : return max(it.has, key=it.has.get)      # mode
  def gap(it,a,b)    : return a != b
  def split(it,lo,hi): return lo, hi                 # is it lo?
  def bins(it,vs,_)  : return [(v, v) for v in dict.fromkeys(vs)]

# Numbers: a running mean, and scatter m2. Here, spread is n * variance.
class Num:
  def __init__(it)     : it.n, it.mu, it.m2 = 0, 0, 0
  def add(it, v)       : 
    it.n += 1; d = v-it.mu; it.mu += d/it.n; it.m2 += d * (v-it.mu)
  def mid(it)          : return it.mu                            # mean
  def spread(it)       : return it.m2
  def gap(it, a, b)    : return abs(norm(it, a) - norm(it, b))
  def split(it, _, hi) : return -BIG, hi                # is it < hi?
  def bins(it, vs, most):
    vs   = sorted(vs)
    step = max(1, len(vs) // most)
    cuts = sorted(set(vs[::step][:most]))[1:]
    return zip([-BIG] + cuts, cuts + [BIG])

# Standard deviation of a Num.
def sd(num): return (num.m2 / max(1, num.n - 1)) ** .5

# -- Tables ---------------------------------------------------------------
# Rows + cols. Names: Upper = Num; ends + or - = goal, ! class, X skip.
class Tbl:
  def __init__(it, names, rows=()):
    it.names, it.rows = names, []
    it.cols = [Num() if s[0].isupper() else Sym() for s in names]
    it.x    = [at for at,s in enumerate(names) if s[-1] not in "+-!X"]
    it.y    = {at: s[-1] == "+"                 # 1,0 = maximize,minimize
               for at,s in enumerate(names) if s[-1] in "+-"}
    adds(rows, it)
  def add(it, row):
    it.rows.append(row)
    for col,v in zip(it.cols, row): add(col, v)

# Add v to a Sym, a Num or a Tbl; skips "?". Returns it.
def add(it, v):
  if v != "?": it.add(v)
  return it

# Add many xs to it.
def adds(xs, it):
  for x in xs: add(it, x)
  return it

# Mean of some numbers.
def mean(xs): return adds(xs, Num()).mu

# Read a table from a csv file; names on the first line.
def read(file): names, *rows = csv(file); return Tbl(names, rows)

# Position of the column to classify.
def klass(tbl): return [s[-1] for s in tbl.names].index("!")

# -- Distance -------------------------------------------------------------
# Squash v to 0..1: the logistic of its z-score.
def norm(num, v):
  z = (v - num.mu) / (sd(num) + 1/BIG)
  return 1 / (1 + exp(-1.7 * max(-3, min(3, z))))

# Gap between two values of a column, 0..1; unknowns are far apart.
def gap(col, a, b):
  return 1 if "?" in (a, b) else col.gap(a, b)

# Distance of row's goals to the ideal: 0 if minimize, 1 if maximize.
def disty(tbl, row):
  d = [norm(tbl.cols[at], row[at]) - best
       for at,best in tbl.y.items()]
  return (sum(x*x for x in d) / len(d)) ** .5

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
