#!/usr/bin/env python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
x.py : hello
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

# -- goals: row to distance from ideal -----------------------------------
def cache(f):
    d={}
    def worker(x):
       if x not in d: d[x] = f(x)
       return d[x]
    return worker

def welford(vs):
  n = mu = m2 = 0
  for v in vs:
    if v != "?":
      n  += 1
      d   = v - mu
      mu += d / n
      m2 += d * (v - mu)
  return mu, (m2 / max(1, n - 1)) ** .5 + 1E-32

def norm(v, mu, sd):
  return 1 / (1 + exp(-1.7 * max(-3, min(3, (v - mu)/sd))))

def yfun(names, rows):
  ys = [(at, s[-1] == "+", *welford(r[at] for r in rows))
        for at,s in enumerate(names) if s[-1] in "+-"]
  def d2h(row):
    d = [norm(row[at], mu, sd) - best for at,best,mu,sd in ys]
    return [(sum(x*x for x in d) / len(d)) ** .5]
  return cache(d2h)

def rfun(names, rows):
  at = [s[-1] for s in names].index("!")
  return lambda r: [r[at]]

def kfun(names, rows):
  at = [s[-1] for s in names].index("!")
  ks = sorted({r[at] for r in rows})
  y  = lambda r: [r[at] == k for k in ks]
  y.ks = ks                            # so show can name the classes
  return y

# -- cut: find best split ------------------------------------------------
def is_x(s): return s[-1] not in "+-!X"
def is_num(s): return s[0].isupper()

def sums(ys): return [sum(c) for c in zip(*ys)]

def gain(i, s, n, all):
  if min(i, n - i) < the.leaf: return 0
  d2 = sum((a/i - (b - a)/(n - i))**2 for a,b in zip(s, all))
  return d2 * i*(n - i)/n

def cut(names, rows, y):
  most, out = 1E-12, None
  for at,s in enumerate(names):
    if is_x(s):
      xys = [(r[at], y(r)) for r in rows if r[at] != "?"]
      n, all = len(xys), sums(v for _,v in xys)
      if is_num(s): xys.sort()
      cuts = (cutNum if is_num(s) else cutSym)(xys, n, all)
      for g,lo,hi in cuts:
        if g > most: most, out = g, (at, lo, hi)
  return out

def cutNum(xys, n, all):       # xys is sorted; split is lo <= x < hi
  left = [0] * len(all)
  for i,(x,y) in enumerate(xys):
    if i and x != xys[i-1][0]:
      yield gain(i, left, n, all), -BIG, x
    left = sums([left, y])

def cutSym(xys, n, all):       # split is x == lo == hi
  seen = {}
  for x,y in xys: seen.setdefault(x, []).append(y)
  for x,ys in seen.items():
    if len(ys) < n:
      yield gain(len(ys), sums(ys), n, all), x, x

# -- tree: split, recurse, show ------------------------------------------
def Tree(names, rows, y):
  tree = o(n   = len(rows),
           mid = [s / len(rows) for s in sums(map(y, rows))],
           bin = cut(names, rows, y))
  if tree.bin:
    yes, no = [], []
    for r in rows: (yes if has(tree.bin, r) else no).append(r)
    tree.yes = Tree(names, yes, y)
    tree.no  = Tree(names, no,  y)
  return tree

def has(bin, row):                     # same as in enuf.py
  at, lo, hi = bin
  if row[at] == "?": return False
  return row[at] == lo if lo == hi else lo <= row[at] < hi

def show(tree, names, ks=None):
  def go(t, txt="", lvl=0):
    mid = " ".join(f"{m:{4 if ks else 9}.2f}" for m in t.mid)
    say = f" : {ks[t.mid.index(max(t.mid))]}" if ks and not t.bin else ""
    print(f"{mid} {t.n:4}  {'|  ' * (lvl-1)}{txt}{say}")
    if t.bin:
      at, lo, hi = t.bin
      a, b = ("==", "!=") if lo == hi else ("<", ">=")
      go(t.yes, f"{names[at]} {a} {hi}", lvl+1)
      go(t.no,  f"{names[at]} {b} {hi}", lvl+1)
  go(tree)

# -- tests: demos --------------------------------------------------------
def test_h(): print(__doc__)

def test_csv(): 
  head,*rows = list(csv(the.file))
  print(*head,sep="\t")
  print(*rows[0],sep="\t")
  print(*rows[-1],sep="\t")

def demo(file, goal):
  names,*rows = csv(file)
  rows = random.sample(rows, 45)
  y = goal(names, rows)
  show(Tree(names, rows, y), names, getattr(y, "ks", None))

def test_ytree(): demo(the.file, yfun)
def test_rtree(): demo("~/gits/moot/regression/housing.csv", rfun)
def test_ktree(): demo("~/gits/moot/classify/diabetes.csv", kfun)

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
