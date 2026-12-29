#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
stats : say when two lists of numbers are too alike to tell apart;
        rank many lists; score a ranking against the truth.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B stats.py [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --cliff   small effect, for Cliff's delta       = 0.195
  --conf    95% confidence, Kolmogorov-Smirnov    = 1.36

COMMANDS:"""
from lib import *

the = settings(__doc__)

# -- Same -----------------------------------------------------------------
# Number of items in sorted xs below v, plus number at or below v.
def below(xs, v): return bisect_left(xs, v) + bisect_right(xs, v)

# Cliff's delta, 0..1: how one-sided are x,y pairs? Needs sorted lists.
def cliffs(xs, ys):
  return abs(sum(below(ys, x) - len(ys) for x in xs)) / len(xs) / len(ys)

# Kolmogorov-Smirnov: largest gap between the cdfs of two sorted lists.
def ks(xs, ys):
  n, m = len(xs), len(ys)
  return max(abs(bisect_right(xs, v) / n - bisect_right(ys, v) / m)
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

# -- Tests ----------------------------------------------------------------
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

if __name__ == "__main__": cli(the, globals())
