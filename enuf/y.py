#!/usr/bin/env python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
y.py : one tree for optimization, regression, classification
(c)2027 Tim Menzies, <timm@ieee.org> MIT License

USAGE: ./y.py [OPTIONS] [COMMANDS]              (read left to right)

OPTIONS:
  --seed    random number seed  = 1234567891
  --leaf    fewest rows in leaf = 3
  --budget  rows to label       = 45
  --show    width.decimals      = 6.0f
  --file    data, as csv = ~/gits/moot/optimize/misc/auto93.csv

COMMANDS:
  --all     run all of the following"""

import os, random, re, sys, traceback
from math import exp
from types import SimpleNamespace as o

# -- read: text to settings, rows ----------------------------------------
BIG = 1E32

def coerce(s):
  for f in (int, float):
    try: return f(s)
    except ValueError: pass
  return {"True": True, "False": False}.get(s, s)

the = o(**{k: coerce(v) for k,v in
           re.findall(r"--(\w+)[^=\n]*= *(\S+)", __doc__)})

def pretty(x):                         # any nested thing, as a string
  if type(x) is float: return format(x, the.show).strip()
  if type(x) is dict:
    return "{" + ", ".join(f"{k}: {pretty(v)}" for k,v in x.items()) + "}"
  if type(x) in (list,tuple,set): return f"[{', '.join(map(pretty, x))}]"
  return str(x)

def cell(x):                           # x, padded to the.show's width
  w = int(the.show.split(".")[0] or 6)
  return f"{x[:w] if type(x) is str else pretty(x):>{w}}"

def csv(f):
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if s1:= line.strip(): 
        yield tuple(coerce(s2.strip()) for s2 in s1.split(","))

def adds(vs, i):
  for v in vs: i.add(v)
  return i

# -- classes: anything polymorphic ---------------------------------------
class Pretty:
  def __repr__(i): return i.__class__.__name__ + pretty(i.__dict__)

class Num(Pretty):
  def __init__(i)  : i.n, i.mu, i.m2 = 0, 0, 0
  def __sub__(i, j):                   # i, without the things in j
    k    = Num()
    k.n  = i.n - j.n
    k.mu = (i.n*i.mu - j.n*j.mu) / k.n
    k.m2 = i.m2 - j.m2 - (j.mu - k.mu)**2 * j.n*k.n/i.n
    return k
  def add(i, v):
    i.n  += 1
    d     = v - i.mu
    i.mu += d / i.n
    i.m2 += d * (v - i.mu)
  def spread(i): return i.m2           # n * variance
  def mid(i)   : return i.mu
  def show(i)  : return cell(i.mu)
  def cut(i, xys, of):                 # split is lo <= x < hi
    xys, yes = sorted(xys, key=lambda xy: xy[0]), of()
    for n,(x,y) in enumerate(xys):
      if n and x != xys[n-1][0]: yield yes, -BIG, x
      yes.add(y)

class Sym(Pretty):
  def __init__(i): i.n, i.has = 0, {}
  def __sub__(i, j):
    k     = Sym()
    k.n   = i.n - j.n
    k.has = {x: n - j.has.get(x, 0) for x,n in i.has.items()}
    return k
  def add(i, v): i.n += 1; i.has[v] = i.has.get(v, 0) + 1
  def spread(i): return i.n - sum(n*n for n in i.has.values()) / i.n
  def mid(i)   : return max(i.has, key=i.has.get)
  def show(i)  : k = i.mid(); return f"{cell(100*i.has[k] / i.n)}% {k}"
  def cut(i, xys, of):                 # split is x == lo == hi
    seen = {}
    for x,y in xys: seen.setdefault(x, of()).add(y)
    for x,yes in seen.items(): yield yes, x, x

class Tbl(Pretty):
  def __init__(i, src):                # first row of src is the names
    i.names, *rows = src
    i.rows = []
    i.cols = [Num() if s[0].isupper() else Sym() for s in i.names]
    i.x    = [at for at,s in enumerate(i.names) if s[-1] not in "+-!X"]
    i.y    = [at for at,s in enumerate(i.names) if s[-1] in "+-"]
    adds(rows, i)
  def add(i, row):
    i.rows.append(row)
    for col,v in zip(i.cols, row):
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

def yfun(tbl):                         # optimize: 0..100, ideal=0
  ys = [(at, tbl.names[at][-1] == "+") for at in tbl.y]
  def d2h(row):
    d = [norm(tbl.cols[at], row[at]) - best for at,best in ys]
    return 100 * (sum(x*x for x in d) / len(d)) ** .5
  return cache(d2h)

def klass(tbl):                        # regress, classify: the ! column
  at = [s[-1] for s in tbl.names].index("!")
  return lambda r: r[at]

# -- tree: split, recurse, show ------------------------------------------
def bestCut(tbl, y, of):                # best cut of any x column
  most, out = 1E-12, None
  for at in tbl.x:
    xys = [(r[at], y(r)) for r in tbl.rows if r[at] != "?"]
    all = adds((v for _,v in xys), of())
    for yes,lo,hi in tbl.cols[at].cut(xys, of):
      if min(yes.n, all.n - yes.n) >= the.leaf:
        g = all.spread() - yes.spread() - (all - yes).spread()
        if g > most: most, out = g, (at, lo, hi)
  return out

def Tree(tbl, y, of):                  # of = Num or Sym; summarizes y
  tree = o(here=adds(map(y, tbl.rows), of()), tbl=tbl,
           bin=bestCut(tbl, y, of))
  if tree.bin:
    yes, no = Tbl([tbl.names]), Tbl([tbl.names])
    for r in tbl.rows: (yes if has(tree.bin, r) else no).add(r)
    tree.yes = Tree(yes, y, of)
    tree.no  = Tree(no,  y, of)
  return tree

def has(bin, row):
  at, lo, hi = bin
  if row[at] == "?": return False
  return row[at] == lo if lo == hi else lo <= row[at] < hi

def mids(tbl, ats):                    # {column name: middle value}
  return {tbl.names[at]: tbl.cols[at].mid() for at in ats}

def show(tree, txt="", lvl=0):
  tbl   = tree.tbl
  goals = mids(tbl, tbl.y)
  if lvl == 0:
    y = ([s for s in tbl.names if s[-1] == "!"] or ["d2h"])[0]
    w = len(tree.here.show())
    print(f"{y[:w]:>{w}} {'n':>4}", *map(cell, goals))
  print(f"{tree.here.show()} {tree.here.n:4}",
        *map(cell, goals.values()),
        f" {'|  ' * (lvl-1)}{txt}")
  if tree.bin:
    at, lo, hi = tree.bin
    a, b = ("==", "!=") if lo == hi else ("<", ">=")
    show(tree.yes, f"{tbl.names[at]} {a} {hi}", lvl+1)
    show(tree.no,  f"{tbl.names[at]} {b} {hi}", lvl+1)

# -- tests: demos ------------------------------------------------------
def test_h():
  "show help"
  print(__doc__)
  for s,f in globals().items():
    if s[:5] == "test_": print(f"  --{s[5:]:8}{f.__doc__}")

def test_csv():
  "show first and last rows"
  head,*rows = list(csv(the.file))
  print(*head,sep="\t")
  print(*rows[0],sep="\t")
  print(*rows[-1],sep="\t")

def test_tbl():
  "show a summary of each column"
  tbl = Tbl(csv(the.file))
  for s,col in zip(tbl.names, tbl.cols): print(f"{s:8} {col}")

def demo(file, goal, of):
  names,*rows = csv(file)
  tbl = Tbl([names, *random.sample(rows, min(the.budget, len(rows)))])
  show(Tree(tbl, goal(tbl), of))

def test_ytree():
  "optimize: goals are the + and - columns"
  demo(the.file, yfun, Num)

def test_rtree():
  "regress: goal is a numeric ! column"
  demo("~/gits/moot/regression/housing.csv", klass, Num)

def test_ktree():
  "classify: goal is a symbolic ! column"
  demo("~/gits/moot/classify/diabetes.csv", klass, Sym)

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
