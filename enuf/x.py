#!/usr/bin/env python3 -B
"""
x.py : hello
(c)2027 Tim Menzies, <timm@ieee.org> MIT License
"""
import os, random, sys, traceback
from types import SimpleNamespace as o

the=o(seed=1234567891)

Sym = dict
Num = lambda: (0,0,0)

def coerce(s):
  for f in (int, float):
    try: return f(s)
    except ValueError: pass
  return {"True": True, "False": False}.get(s, s)

def csv(f):
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if s1:= line.strip(): 
          yield [coerce(s2.strip()) for s2 in s1.split(",")]

def test_h(): print(__doc__)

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
