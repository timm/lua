#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""data : the simplest data model: Num, Sym, and tables of them"""
# (c) 2027 Tim Menzies <timm@ieee.org>, MIT license
from math import exp
from lib import *

BIG = 1E32

# -- Columns --------------------------------------------------------------
# Symbols: symbol -> how often it was seen.
class Sym:
  def __init__(it): it.n, it.has = 0, {}
  def add(it, v): it.n += 1; it.has[v] = it.has.get(v, 0) + 1
  # Middle: the mode.
  def mid(it):
    return max(sorted(it.has, key=str), key=it.has.get, default="?")
  # n * variance, summed over one 0/1 column per symbol (so, n * gini).
  def spread(it): return it.n - sum(n*n for n in it.has.values()) / it.n

# Numbers: enough for a mean and an sd.
class Num:
  def __init__(it): it.n = it.mu = it.m2 = 0
  # Welford's running mean and sd.
  def add(it, v):
    it.n  += 1
    d      = v - it.mu
    it.mu += d / it.n
    it.m2 += d * (v - it.mu)
  def mid(it): return it.mu
  # n * variance.
  def spread(it): return it.m2

# Standard deviation of a Num.
def sd(num): return 0 if num.n < 2 else (num.m2 / (num.n - 1)) ** .5

# -- Tables ---------------------------------------------------------------
# Rows + cols. Names: Upper = Num; ends + or - = goal, ! class, X skip.
class Tbl:
  def __init__(it, src):
    src = iter(src); names = next(src)
    it.rows, it.cols = [], o(
      names=names, all=[Num() if s[0].isupper() else Sym() for s in names],
      x=[at for at,s in enumerate(names) if s[-1] not in "-+!X"],
      y={at: s[-1] == "+" for at,s in enumerate(names) if s[-1] in "-+"},
      klass=next((at for at,s in enumerate(names) if s[-1] == "!"), None))
    adds(src, it)
  # Keep the row; update every column.
  def add(it, row):
    it.rows.append(row)
    for col,v in zip(it.cols.all, row): add(col, v)

# Update a Sym, a Num or a Tbl with v; skips "?". Returns it.
def add(it, v):
  if v != "?": it.add(v)
  return it

# Add many xs to it (a new Num, if none given).
def adds(xs, it=None):
  it = it or Num()
  for x in xs: add(it, x)
  return it

# Mean of some numbers.
def mean(xs): return adds(xs).mu

# Median of some numbers; better than the mean, for skewed y values.
def med(xs): return sorted(xs)[len(xs) // 2]

# A new table with tbl's columns, holding rows.
def clone(tbl, rows=()): return Tbl([tbl.cols.names, *rows])

# -- Bins -----------------------------------------------------------------
# List of (lo,hi): up to `bins` equal-frequency bins, -BIG to BIG.
def discretize(xs, bins=5):
  xs   = sorted(x for x in xs if x != "?")
  cuts = sorted(set(xs[::max(1, len(xs) // bins)][:bins]))[1:]
  return list(zip([-BIG] + cuts, cuts + [BIG]))

# List of (at,lo,hi), for every bin of every x column.
def xbins(tbl, bins=5):
  return [(at, lo, hi) for at in tbl.cols.x for col in [tbl.cols.all[at]]
          for lo,hi in ([(x,x) for x in sorted(col.has, key=str)]
                        if type(col) is Sym else
                        discretize([r[at] for r in tbl.rows], bins))]

# True if x is the symbol lo, or lo <= x < hi. Unknowns are never in.
def within(x, lo, hi):
  return x != "?" and (x == lo if lo == hi else lo <= x < hi)

# The bins, and a function: row -> bins holding it (fast: few per column).
def index(tbl, bins=5):
  bs, syms, nums = xbins(tbl, bins), {}, {}
  for i,(at,lo,hi) in enumerate(bs):
    if lo == hi: syms.setdefault(at, {})[lo] = i    # a name: look it up
    else: nums.setdefault(at, []).append((i,lo,hi)) # a range: find it
  def holds(row):
    out = [has[row[at]] for at,has in syms.items() if row[at] in has]
    for at,b in nums.items():
      for i,lo,hi in b:
        if within(row[at], lo, hi): out.append(i); break
    return out
  return bs, holds

# -- Distance -------------------------------------------------------------
# Squash v to 0..1: the logistic of its z-score.
def norm(num, v):
  if v == "?": return v
  z = (v - num.mu) / (sd(num) + 1e-32)
  return 1 / (1 + exp(-1.7 * max(-3, min(3, z))))

# Gap between two values of a column, 0..1; unknowns are far apart.
def gap(col, a, b):
  if a == b: return 0
  if "?" in (a, b) or type(col) is Sym: return 1
  return abs(norm(col, a) - norm(col, b))

# Combine a list of gaps into one distance, 0..1 (p=2: Euclidean).
def minkowski(xs, p=2): return (sum(x**p for x in xs) / len(xs)) ** (1/p)

# Distance of row's y values to the ideal (0 if minimize, 1 if maximize).
def disty(tbl, row, p=2):
  return minkowski([abs(norm(tbl.cols.all[at], row[at]) - goal)
                    for at,goal in tbl.cols.y.items()], p)

# A function: row -> 100 if as good as tbl's best row, 0 if average.
def win(tbl):
  ds = [disty(tbl, r) for r in tbl.rows]; lo, mu = min(ds), mean(ds)
  return lambda r: 100 * (mu - disty(tbl, r)) / (mu - lo + 1e-32)

# -- Tests ----------------------------------------------------------------
def test_num():
  "mean and sd match the textbook answer"
  num = adds([2,4,4,4,5,5,7,9])
  print(" ", show(num))
  assert num.n == 8 and round(num.mu,3) == 5 and round(sd(num),3) == 2.138

def test_sym():
  "a Sym counts its symbols; '?' is skipped"
  sym = adds("aaab?", Sym())
  print(" ", show(sym.has))
  assert sym.has == dict(a=3, b=1)

def test_tbl():
  "names say which columns are x, or y goals"
  tbl = Tbl(csv(EG)); names = tbl.cols.names
  print("  x", *[names[at] for at in tbl.cols.x])
  print("  y", *[names[at] for at in tbl.cols.y])
  assert len(tbl.rows) == 398 and len(tbl.cols.x) == 4
  assert tbl.cols.y == {5:0, 6:1, 7:1}

def test_cuts():
  "each bin starts where the last one ended"
  bins = discretize(["?", *range(100)], 4)
  for lo,hi in bins: print(f"  {lo} to {hi}")
  assert len(bins) == 4 and bins[0][0] == -BIG and bins[3][1] == BIG
  assert all(a[1] == b[0] for a,b in zip(bins, bins[1:]))

def test_disty():
  "show rows nearest, furthest from ideal"
  tbl = Tbl(csv(EG)); d = lambda r: disty(tbl, r)
  rows = sorted(tbl.rows, key=d)
  for r in rows[:2] + rows[-2:]: print(" ", show(d(r)), show(r))
  assert 0 <= d(rows[0]) < d(rows[-1]) <= 1

if __name__ == "__main__": cli(o(), globals())
