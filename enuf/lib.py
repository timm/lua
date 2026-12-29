#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""lib : tricks that know nothing of tables or settings"""
# (c) 2027 Tim Menzies <timm@ieee.org>, MIT license
import glob, os, random, re, sys
from bisect import bisect_left, bisect_right
from types import SimpleNamespace as o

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

# Print a sorted list of numbers, ten per line; then its quartiles.
def report(xs):
  for i in range(0, len(xs), 10):
    print("".join(f"{show(x):>4}" for x in xs[i:i+10]))
  print("\n  n", len(xs), *[f"q{p} {show(xs[len(xs) * p // 100])}"
                            for p in (10,25,50,75) if xs])

# Report, and return, sorted fn(file) for each csv under dir. Skips Nones.
def many(fn, dir):
  files = sorted(glob.glob(path(dir) + "/**/*.csv", recursive=True))
  out = sorted(x for x in map(fn, files) if x is not None)
  report(out)
  return out

# -- Control --------------------------------------------------------------
# Settings, from the '  --key  text = default' lines of a help string.
def settings(doc):
  return o(**{k: coerce(v) for k,v in
              re.findall(r"\n  --(\w+)[^=\n]*=\s*(\S+)", doc)})

# --x runs test_x (--all: each, bar moot); --key value sets the.key; -h.
def cli(the, g):
  eg = {k[5:]: f for k,f in g.items()
        if k[:5] == "test_" and f.__module__ == "__main__"}
  todo = sys.argv[1:] or ["-h"]
  while todo:
    k = todo.pop(0).lstrip("-")
    if k == "h":
      print(g["__doc__"])
      for name,f in eg.items(): print(f"  --{name:9} {f.__doc__}")
    elif k == "all":
      for name,f in eg.items():
        if name != "moot": print("\n# " + name); f()
    elif k in eg: eg[k]()
    elif type(vars(the).get(k)) is bool: vars(the)[k] ^= True
    elif k in vars(the) and todo: vars(the)[k] = coerce(todo.pop(0))
    else: sys.exit(f"unknown {k} (try -h)")

# -- Tests ----------------------------------------------------------------
EG = "~/gits/moot/optimize/misc/auto93.csv"      # a small example file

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

if __name__ == "__main__": cli(o(), globals())
