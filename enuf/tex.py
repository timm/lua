#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
"""
tex : copy real code into a paper, so listings and code never drift.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: python3 -B tex.py paper.tex     (rewrites paper.tex)

In the paper, '%< file.py name1 name2' starts a listing and '%>' ends
it. All between is replaced. Complains if a listing uses a name that no
listing defines, or sets a name that it never uses. Lines such as
'mean(xs)  # what it does' tell of helpers whose code is not shown.
In 'code' listings (not 'codefull'), a call to a function shown in some
other 'code' listing gets a comment '# see line N'."""
import ast, builtins, keyword, os, re, sys

HERE  = os.path.dirname(os.path.abspath(__file__)) + "/"
KNOWN = {*dir(builtins), "the", "_"}
LIST  = (r"^%< ([^\n]*)\n(?:\\par[^\n]*\n)?"
         r"\\begin\{(\w+)\}.*?^%>")
HIDE  = r"^(\w+)(?:\((.*?)\)| += \S+)? +# "    # a helper, told but not shown
BOX   = "\\par\\noindent\\begin{minipage}{\\linewidth}\n" # unbroken
WIDE  = 77                                       # most characters per line
WORDS = r"\b(" + "|".join(keyword.kwlist) + r")\b"

# name -> (syntax tree, lines of code), for the top level of a file.
def parts(file):
  src = open(HERE + file).read(); lines = src.split("\n")
  return {n.name if hasattr(n, "name") else n.targets[0].id:
            (n, lines[n.lineno-1 : n.end_lineno])
          for n in ast.parse(src).body
          if hasattr(n, "name") or
             isinstance(n, ast.Assign) and hasattr(n.targets[0], "id")}

# One line of code, as LaTeX: bold keywords, but not in comments.
def tex(line):
  code, hash, note = line.partition("#")
  code = re.sub(r"([{}])", r"\\\1", code)
  return re.sub(WORDS, r"\\kw{\1}", code) + hash + note

# {line: {name}}: where to note the calls from n to other functions in
# `on`. If the call's line is full, try later lines of its statement;
# failing that, use the first line of n.
def sees(n, lines, on):
  out, last = {}, {}
  for s in ast.walk(n):
    if isinstance(s, ast.stmt) and not hasattr(s, "body"):
      for x in ast.walk(s):
        if isinstance(x, ast.Call): last[x] = s.end_lineno
  for x in ast.walk(n):
    if isinstance(x, ast.Call) and getattr(x.func, "id", n.name) != n.name \
       and x.func.id in on:
      at   = x.lineno - n.lineno
      room = lambda i: len(lines[i].rstrip() + see(out.get(i, set())
                           | {x.func.id}, lambda _: "999")) <= WIDE
      at   = next((i for i in range(at, last.get(x, x.lineno)-n.lineno+1)
                   if room(i)), 0)
      out.setdefault(at, set()).add(x.func.id)
  return out

# The comment that points to some functions.
def see(ks, ref=lambda k: f"\\ref{{ln:{k}}}"):
  return f" # see line{'s' * (len(ks) > 1)} " + ", ".join(map(ref, sorted(ks)))

# Lines of function n as LaTeX, labelled, with pointers to other functions.
def linked(n, lines, on):
  if n.name not in on: return [tex(s) for s in lines]
  at  = sees(n, lines, on)
  out = [tex(s.rstrip()) for s in lines]
  out[0] += f"\\label{{ln:{n.name}}}"
  for i,ks in at.items():
    out[i] += see(ks) if i else \
              "  # " + ", ".join(f"{k}: see line \\ref{{ln:{k}}}" for k in ks)
  return out

# Names set, and names used, by some code.
def names(tree):
  sets, uses = set(), set()
  for n in ast.walk(tree):
    if   isinstance(n, ast.arg): sets |= {n.arg}
    elif isinstance(n, ast.Name):
      if isinstance(n.ctx, ast.Load): uses |= {n.id}
      else: sets |= {n.id}
  return sets, uses

# Arguments of a function, or of a class's __init__.
def heads(n):
  if isinstance(n, ast.ClassDef):
    n = next(x for x in n.body if x.name == "__init__")
    return [a.arg for a in n.args.args[1:]]
  return [a.arg for a in n.args.args] if hasattr(n, "args") else []

if __name__ == "__main__":
  paper = open(sys.argv[1]).read(); shown, bad = {}, 0
  on = {k for m in re.finditer(LIST, paper, flags=re.S | re.M)
          if m[2] == "code" for k in m[1].split()[1:]}
  def listing(m):
    file, *todo = m[1].split(); all = parts(file)
    shown.update({k: all[k][0] for k in todo})
    code = "\n".join(s for k in todo for s in linked(*all[k], on))
    ns   = [all[k][0] for k in todo]
    return (f"%< {m[1]}\n{BOX}\\begin{{{m[2]}}}\n{code}\n"
            f"\\end{{{m[2]}}}\n\\src{{{file}}}{{{ns[0].lineno}--"
            f"{ns[-1].end_lineno}}}\n\\end{{minipage}}\n%>")
  paper = re.sub(LIST, listing, paper, flags=re.S | re.M)
  real  = {k: n for f in ("enuf.py", "enuf_eg.py")
                for k,(n,_) in parts(f).items()}
  for k,args in re.findall(HIDE, paper, flags=re.M):
    KNOWN.add(k); n = real.get(k)
    if k != "o" and heads(n) != re.findall(r"\w+", args):
      bad += 1; print(k, "takes", heads(n), "not", args)
  for k,n in shown.items():
    sets, uses = names(n)
    for x in uses - sets - KNOWN - {*shown}: bad += 1; print(k,"undef",x)
    for x in sets - uses - KNOWN - {k}:      bad += 1; print(k,"unused", x)
    for x in re.findall(r"\bthe\.(\w+)", ast.unparse(n)):
      if f"the.{x} " not in paper: bad += 1; print(k,"unlisted", x)
  open(sys.argv[1], "w").write(paper)
  print(len(shown), "listed;", bad, "problems"); sys.exit(bad > 0)
