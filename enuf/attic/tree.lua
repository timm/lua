#!/usr/bin/env lua
-- vim: set et ts=2 sw=2 sts=2 cc=75 :
local _ENV = setmetatable({}, {__index = require"data"})
if setfenv then setfenv(1, _ENV) end

help = [[
tree : one tree for three tasks. Always split to cut the variance of y;
       only y changes (a class, a number, or distance to heaven).
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: lua tree.lua [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --bins   cuts to try, per numeric column  = 16
  --leaf   smallest leaf                    = 3
  --eps    plans skip gaps under eps * max  = 0.1
  --file   csv data = ~/gits/moot/optimize/misc/auto93.csv

COMMANDS:]]

the = settings(help)

-- -- Learn ---------------------------------------------------------------
-- Does this bin hold this row?
function has(bin, row) return within(row[bin[1]], bin[2], bin[3]) end

-- Split rows on the bin that most cuts the spread of y; is = Num or Sym.
-- Here, pull[at] is the most that any one split on `at` cuts that spread.
function Tree(tbl, y, is, small,    it,lo,a,b,s,at)
  small = small or the.leaf
  it = {here = adds(map(tbl.rows, y), is()), cols = tbl.cols.all, pull={}}
  lo = it.here:spread() - 1e-9
  for _,bin in ipairs(it.here.n >= 2*small and
                      xbins(tbl, the.bins) or {}) do
    if bin[2] ~= bin[3] then bin[2] = -BIG end
    a, b = is(), is()
    for _,r in ipairs(tbl.rows) do add(has(bin,r) and a or b, y(r)) end
    if min(a.n, b.n) >= small then
      s, at = a:spread() + b:spread(), bin[1]
      it.pull[at] = max(it.pull[at] or 0, it.here:spread() - s)
      if s < lo then lo, it.bin = s, bin end end end
  if it.bin then
    a, b = clone(tbl), clone(tbl)
    for _,r in ipairs(tbl.rows) do add(has(it.bin,r) and a or b, r) end
    it.yes, it.no = Tree(a, y, is, small), Tree(b, y, is, small) end
  return it end

-- The y summary (a Num or a Sym) of the leaf that holds row.
function leaf(it, row)
  while it.bin do it = has(it.bin, row) and it.yes or it.no end
  return it.here end

-- Copy row; walk to the best leaf, moving to the middle of each better
-- half; then close the other gaps to that leaf, if they matter to y.
function plan(tree, row,    new,root,at,kid,score,big)
  new, root, big = map(row, function(x) return x end), tree, 0
  while tree.bin do
    at  = tree.bin[1]
    kid = tree.yes.here.mu < tree.no.here.mu and tree.yes or tree.no
    if has(tree.bin, new) ~= (kid == tree.yes) then
      new[at] = kid.cols[at]:mid() end
    tree = kid end
  score = function(at) return tree.cols[at].n == 0 and 0 or
    root.pull[at] * gap(root.cols[at], row[at], tree.cols[at]:mid()) end
  for at in pairs(root.pull) do big = max(big, score(at)) end
  for at in pairs(root.pull) do
    if new[at] == row[at] and score(at) > the.eps * big then
      new[at] = tree.cols[at]:mid() end end
  return new end

-- Print the tree, one leaf per line.
function branches(it, tbl, pre,    s)
  pre = pre or ""
  if not it.bin then return print("  "..show(it.here).." if"..pre) end
  s = " "..tbl.cols.names[it.bin[1]]
  branches(it.yes, tbl, pre..s..(it.bin[2] == it.bin[3] and "==" or "<")
                           ..show(it.bin[3]))
  branches(it.no,  tbl, pre..s..(it.bin[2] == it.bin[3] and "~=" or ">=")
                           ..show(it.bin[3])) end

-- -- Tests ---------------------------------------------------------------
eg = {}

-- One 50:50 split of a file; table, train table, test rows.
function half(file,    tbl)
  tbl = Tbl(csv(file))
  for train,test in xval(tbl.rows, 1) do
    return tbl, clone(tbl, train), test end end

function eg.regress() -- MAE beats the mean's
  local y,tree1,mean1,tbl,train,test,tree,mu,err
  tbl, train, test = half(EG)
  y     = function(r) return disty(tbl, r) end
  tree1 = function(r) return abs(leaf(tree, r).mu - y(r)) end
  mean1 = function(r) return abs(mu - y(r)) end
  tree  = Tree(train, y, Num)
  mu    = mean(map(train.rows, y))
  err   = mean(map(test, tree1)) / mean(map(test, mean1))
  print("  MAE / MAE(mean) = "..show(err))
  assert(err < 1) end

function eg.classify() -- AUC beats a coin toss
  local y,prob,pair,scored,tbl,train,test,at,tree,s
  tbl, train, test = half"~/gits/moot/classify/diabetes.csv"
  at = tbl.cols.klass
  y      = function(r)   return r[at] end
  prob   = function(k,s) return (s.has[k] or 0) / s.n end
  pair   = function(k,r) return {prob(k, leaf(tree,r)), y(r) == k} end
  scored = function(k)   return function(r) return pair(k,r) end end
  tree   = Tree(train, y, Sym)
  for _,k in ipairs(keys(tbl.cols.all[at].has)) do
    s = require"stats".auc(map(test, scored(k)))
    print("  "..k.." AUC = "..show(s))
    assert(s > .5) end end

-- Label 45 train rows; check the tree's top 5 test rows; win of the best.
function optimize(tbl, wins, train, test)
  local first,y,guess,tree
  first = function(n,u) return {unpack(u, 1, n)} end
  y     = function(r)   return disty(train, r) end
  guess = function(a,b) return leaf(tree,a).mu < leaf(tree,b).mu end
  train = clone(tbl, first(45, train))
  tree  = Tree(train, y, Num)
  return max(unpack(map(first(5, sorted(test, guess)), wins))), tree end

function eg.optimize() -- one split: the tree, and its win
  local tbl,train,test,best,tree
  tbl, train, test = half(the.file)
  best, tree = optimize(tbl, win(tbl), train.rows, test)
  branches(tree, tbl)
  print("  win = "..show(best))
  assert(best > 50) end

function eg.plan() -- all plans must end in one leaf
  local worse,y,tbl,train,test,tree,row,new
  tbl, train, test = half(the.file)
  y     = function(r)   return disty(train, r) end
  worse = function(a,b) return leaf(tree,a).mu > leaf(tree,b).mu end
  train = clone(tbl, {unpack(train.rows, 1, 45)})
  tree  = Tree(train, y, Num)
  row   = sorted(test, worse)[1]
  new   = plan(tree, row)
  for at,s in ipairs(tbl.cols.names) do
    if new[at] ~= row[at] then
      print("  "..s.." : "..show(row[at]).." to "..show(new[at])) end end
  for _,r in ipairs(test) do
    assert(leaf(tree, plan(tree, r)) == leaf(tree, new)) end end

function eg.wins() -- just one number: mean win, 5x2 cross-val
  local tbl,wins,out
  tbl = Tbl(csv(the.file)); wins, out = win(tbl), {}
  for train,test in xval(tbl.rows) do
    push(out, (optimize(tbl, wins, train, test))) end
  print(round(mean(out), 0)) end

if (arg[0] or ""):find"tree.lua" then cli(the, eg, help) end

return _ENV
