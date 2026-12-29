#!/usr/bin/env lua
-- vim: set et ts=2 sw=2 sts=2 cc=75 :
local _ENV = setmetatable({}, {__index = require"tree"})
if setfenv then setfenv(1, _ENV) end

help = [[
points : predict with a table of points per bin, plus one tree.
         Both just cut the variance of y; small samples count for less.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: lua points.lua [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --bins    bins per numeric column            = 16
  --leaf    smallest leaf, for regress         = 3
  --cleaf   smallest leaf, for classify        = 10
  --rounds  passes over the columns            = 5
  --rate    fraction of the error fixed a pass = 0.1
  --few     bins with fewer rows than this are doubted    = 20
  --doubt   ditto, for leaves; they lean on their parents = 5

COMMANDS:]]

for k,v in pairs(settings(help)) do the[k] = v end -- shared with tree.lua

-- -- Learn ---------------------------------------------------------------
-- Learn points per bin. Returns row -> prediction, errors, bins, points.
function Points(tbl, y,    mu,left,bs,holds,rows,pts,d)
  mu, left, rows, pts = mean(map(tbl.rows, y)), {}, {}, {}
  bs, holds = index(tbl, the.bins)
  for i,_ in ipairs(bs) do rows[i], pts[i] = {}, 0 end
  for _,r in ipairs(tbl.rows) do
    left[r] = y(r) - mu
    for _,i in ipairs(holds(r)) do push(rows[i], r) end end
  for _ = 1,the.rounds do
    for i,rs in ipairs(rows) do
      d = 0; for _,r in ipairs(rs) do d = d + left[r] end
      d = the.rate * d / (#rs + the.few)
      pts[i] = pts[i] + d
      for _,r in ipairs(rs) do left[r] = left[r] - d end end end
  return function(r,    s)
    s = mu; for _,i in ipairs(holds(r)) do s = s + pts[i] end
    return s end, left, bs, pts end

-- Like leaf(), but each node's f is blended with its parent's.
function smooth(tree, row, f,    v,n)
  v = f(tree.here)
  while tree.bin do
    tree = has(tree.bin, row) and tree.yes or tree.no
    n = tree.here.n
    v = (n * f(tree.here) + the.doubt * v) / (n + the.doubt)
  end
  return v end

-- Returns row -> number: the points, then a tree on what they got wrong.
function regress(tbl, y,    points,left,tree)
  points, left = Points(tbl, y)
  tree = Tree(tbl, function(r) return left[r] end, Num)
  return function(r)
    return points(r) + smooth(tree, r, function(num) return num.mu end)
    end, tree end

-- Returns row,k -> score for class k: k's points, plus half a tree's vote.
function classify(tbl, y,    points,tree)
  points, tree = {}, Tree(tbl, y, Sym, the.cleaf)
  for _,k in ipairs(keys(tree.here.has)) do
    points[k] = Points(tbl, function(r)
      return y(r) == k and 1 or 0 end) end
  return function(r, k)
    return points[k] and points[k](r) + smooth(tree, r, function(sym)
      return .5 * (sym.has[k] or 0) / sym.n end) or 0 end, tree end

-- -- Tests ---------------------------------------------------------------
eg = {}

function eg.points() -- the strongest bins, for distance to heaven
  local y,strong,tbl,bs,pts,out,_
  tbl = Tbl(csv(EG)); out = {}
  y      = function(r)   return disty(tbl, r) end
  strong = function(a,b) return abs(a[1]) > abs(b[1]) end
  _, _, bs, pts = Points(tbl, y)
  for i,b in ipairs(bs) do push(out, {pts[i], b}) end
  for i,x in ipairs(sorted(out, strong)) do
    if i <= 8 then
      print(("  %6s  %s : %s"):format(show(round(x[1], 3)),
            tbl.cols.names[x[2][1]], show{x[2][2], x[2][3]})) end end
  assert(#out == #bs) end

function eg.regress() -- MAE beats the mean's
  local y,err1,err0,tbl,train,test,guess,mu,err
  tbl, train, test = half(EG)
  y     = function(r) return disty(tbl, r) end
  err1  = function(r) return abs(guess(r) - y(r)) end
  err0  = function(r) return abs(mu - y(r)) end
  guess = regress(train, y)
  mu    = mean(map(train.rows, y))
  err   = mean(map(test, err1)) / mean(map(test, err0))
  print("  MAE / MAE(mean) = "..show(err))
  assert(err < 1) end

function eg.classify() -- AUC beats a coin toss
  local y,scored,tbl,train,test,guess,s
  tbl, train, test = half"~/gits/moot/classify/diabetes.csv"
  y      = function(r) return r[tbl.cols.klass] end
  scored = function(k)
             return function(r) return {guess(r,k), y(r) == k} end end
  guess  = classify(train, y)
  for _,k in ipairs(keys(train.cols.all[tbl.cols.klass].has)) do
    s = require"stats".auc(map(test, scored(k)))
    print("  "..k.." AUC = "..show(s))
    assert(s > .5) end end

if (arg[0] or ""):find"points.lua" then cli(the, eg, help) end

return _ENV
