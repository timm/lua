#!/usr/bin/env python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
y.py : one tree for optimization, regression, classification
(c)2027 Tim Menzies, <timm@ieee.org> MIT License
"""
import os, random, sys, traceback
from math import exp
from types import SimpleNamespace as o

# -- config: settings, constants -----------------------------------------
the=o(seed=1234567891,leaf=3,file="~/gits/moot/optimize/misc/auto93.csv")
BIG = 1E32

# -- read: text to rows --------------------------------------------------
def coerce(s):
  for f in (int, float):
    try: return f(s)
    except ValueError: pass
  return {"True": True, "False": False}.get(s, s)

def csv(f):
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if s1:= line.strip(): 
        yield tuple(coerce(s2.strip()) for s2 in s1.split(","))

# -- classes: anything polymorphic ---------------------------------------
class Pretty:
  def __repr__(it): return it.__class__.__name__ + str(it.__dict__)

class Num(Pretty):
  def __init__(it): it.n, it.mu, it.m2 = 0, 0, 0
  def __sub__(it, b):                  # it, without the things in b
    c    = Num()
    c.n  = it.n - b.n
    c.mu = (it.n*it.mu - b.n*b.mu) / c.n
    c.m2 = it.m2 - b.m2 - (b.mu - c.mu)**2 * b.n*c.n/it.n
    return c
  def add(it, v):
    it.n  += 1
    d      = v - it.mu
    it.mu += d / it.n
    it.m2 += d * (v - it.mu)
  def spread(it): return it.m2         # n * variance
  def show(it): return f"{it.mu:9.2f}"
  def cut(it, xys, of):                # split is lo <= x < hi
    xys, yes = sorted(xys, key=lambda xy: xy[0]), of()
    for i,(x,y) in enumerate(xys):
      if i and x != xys[i-1][0]:
        yield yes, -BIG, x
      yes.add(y)

class Sym(Pretty):
  def __init__(it): it.n, it.has = 0, {}
  def __sub__(it, b):
    c     = Sym()
    c.n   = it.n - b.n
    c.has = {k: n - b.has.get(k, 0) for k,n in it.has.items()}
    return c
  def add(it, v): it.n += 1; it.has[v] = it.has.get(v, 0) + 1
  def spread(it):                      # n * gini
    return it.n - sum(n*n for n in it.has.values()) / it.n
  def show(it):
    k = max(it.has, key=it.has.get)
    return f"{it.has[k] / it.n:.2f} {k}"
  def cut(it, xys, of):                # split is x == lo == hi
    seen = {}
    for x,y in xys: seen.setdefault(x, of()).add(y)
    for x,yes in seen.items():
      yield yes, x, x

class Tbl(Pretty):
  def __init__(it, src):               # first row of src is the names
    it.names, *rows = src
    it.rows = []
    it.cols = [Num() if s[0].isupper() else Sym() for s in it.names]
    it.x    = [at for at,s in enumerate(it.names) if s[-1] not in "+-!X"]
    for row in rows: it.add(row)
  def add(it, row):
    it.rows.append(row)
    for col,v in zip(it.cols, row):
      if v != "?": col.add(v)

# -- goals: row to y value ---------------------------------------
def cache(f):
    d={}
    def worker(x):
       if x not in d: d[x] = f(x)
       return d[x]
    return worker

def norm(num, v):
  z = (v - num.mu) / ((num.m2 / max(1, num.n - 1)) ** .5 + 1E-32)
  return 1 / (1 + exp(-1.7 * max(-3, min(3, z))))

def yfun(tbl):                         # optimize: distance to ideal
  ys = [(at, s[-1] == "+") for at,s in enumerate(tbl.names)
        if s[-1] in "+-"]
  def d2h(row):
    d = [norm(tbl.cols[at], row[at]) - best for at,best in ys]
    return (sum(x*x for x in d) / len(d)) ** .5
  return cache(d2h)

def klass(tbl):                        # regress, classify: the ! column
  at = [s[-1] for s in tbl.names].index("!")
  return lambda r: r[at]

# -- tree: split, recurse, show ------------------------------------------
def adds(vs, it):
  for v in vs: it.add(v)
  return it

def best(tbl, rows, y, of):            # best cut of any x column
  most, out = 1E-12, None
  for at in tbl.x:
    xys = [(r[at], y(r)) for r in rows if r[at] != "?"]
    all = adds((v for _,v in xys), of())
    for yes,lo,hi in tbl.cols[at].cut(xys, of):
      if min(yes.n, all.n - yes.n) >= the.leaf:
        g = all.spread() - yes.spread() - (all - yes).spread()
        if g > most: most, out = g, (at, lo, hi)
  return out

def Tree(tbl, y, of, rows=None):       # of = Num or Sym; summarizes y
  rows = rows or tbl.rows
  tree = o(here=adds(map(y, rows), of()), bin=best(tbl, rows, y, of))
  if tree.bin:
    yes, no = [], []
    for r in rows: (yes if has(tree.bin, r) else no).append(r)
    tree.yes = Tree(tbl, y, of, yes)
    tree.no  = Tree(tbl, y, of, no)
  return tree

def has(bin, row):
  at, lo, hi = bin
  if row[at] == "?": return False
  return row[at] == lo if lo == hi else lo <= row[at] < hi

def show(tree, names, txt="", lvl=0):
  print(f"{tree.here.show()} {tree.here.n:4}  {'|  ' * (lvl-1)}{txt}")
  if tree.bin:
    at, lo, hi = tree.bin
    a, b = ("==", "!=") if lo == hi else ("<", ">=")
    show(tree.yes, names, f"{names[at]} {a} {hi}", lvl+1)
    show(tree.no,  names, f"{names[at]} {b} {hi}", lvl+1)

# -- tests: demos --------------------------------------------------------
def test_h(): print(__doc__)

def test_csv(): 
  head,*rows = list(csv(the.file))
  print(*head,sep="\t")
  print(*rows[0],sep="\t")
  print(*rows[-1],sep="\t")

def test_tbl():
  tbl = Tbl(csv(the.file))
  for s,col in zip(tbl.names, tbl.cols): print(f"{s:8} {col}")

def demo(file, goal, of):
  names,*rows = csv(file)
  tbl = Tbl([names, *random.sample(rows, 45)])
  show(Tree(tbl, goal(tbl), of), names)

def test_ytree(): demo(the.file, yfun, Num)
def test_rtree(): demo("~/gits/moot/regression/housing.csv", klass, Num)
def test_ktree(): demo("~/gits/moot/classify/diabetes.csv", klass, Sym)

# -- main: run the command line ------------------------------------------
def run(f, the, pre=""):
  print(pre, end=""); random.seed(the.seed)
  try: f(); return 0
  except Exception: traceback.print_exc(); return 1

def cli(the, g):
  d, todo, bad = vars(the), sys.argv[1:] or ['-h'], 0
  while todo:
    k = todo.pop(0).lstrip('-')
    if k == 'all': todo = [s[5:] for s in g if s[:5] == 'test_'] + todo
    elif f := g.get('test_' + k) : bad += run(f, the, f'\n# {k}\n')
    elif type(d.get(k)) is bool  : d[k] = not d[k]
    elif k in d and todo         : d[k] = coerce(todo.pop(0))
    else                         : sys.exit(f'unknown {k} (try -h)')
  sys.exit(bad)

if __name__ == "__main__": cli(the, globals())
