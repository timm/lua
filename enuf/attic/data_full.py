#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""data : the simplest data model: Num, Sym, and tables of them"""
# (c) 2027 Tim Menzies <timm@ieee.org>, MIT license
from math import exp
from lib import *

BIG = 1E32                                # bigger than any number

# -- Columns --------------------------------------------------------------
# Sym and Num share their methods, so no other code forks on type.
# Symbols: how often each was seen. Here, spread is n * gini.
class Sym:
  def __init__(it)   : it.n, it.has = 0, {}
  def add(it,v)      : it.n += 1; it.has[v] = 1 + it.has.get(v, 0)
  def mid(it)        : return max(it.has, key=it.has.get)      # mode
  def spread(it)     : return it.n - sum(k*k for k in it.has.values())/it.n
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

# -- Tests ----------------------------------------------------------------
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

if __name__ == "__main__": cli(o(), globals())
