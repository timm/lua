#!/usr/bin/env lua
-- vim: set et ts=2 sw=2 sts=2 cc=75 :
-- data : the simplest data model: Num, Sym, and tables of them
-- (c) 2027 Tim Menzies <timm@ieee.org>, MIT license
local _ENV = setmetatable({}, {__index = require"lib"})
if setfenv then setfenv(1, _ENV) end

abs, exp, max, min = math.abs, math.exp, math.max, math.min
BIG = 1E32
NUM, SYM, TBL = {}, {}, {}

-- -- Columns -------------------------------------------------------------
-- Symbols: symbol -> how often it was seen.
function Sym() return new(SYM, {n=0, has={}}) end

-- Numbers: enough for a mean and an sd.
function Num() return new(NUM, {n=0, mu=0, m2=0}) end

-- Count one more v.
function SYM.add(it, v)
  it.n, it.has[v] = it.n + 1, (it.has[v] or 0) + 1 end

-- Welford's running mean and sd.
function NUM.add(it, v,    d)
  it.n  = it.n + 1
  d     = v - it.mu
  it.mu = it.mu + d / it.n
  it.m2 = it.m2 + d * (v - it.mu) end

-- Standard deviation of a Num.
function sd(num) return num.n < 2 and 0 or (num.m2 / (num.n - 1)) ^ .5 end

-- n * variance.
function NUM.spread(it) return it.m2 end

-- n * variance, summed over one 0/1 column per symbol (so, n * gini).
function SYM.spread(it,    s)
  s = 0; for _,n in pairs(it.has) do s = s + n * n end
  return it.n - s / it.n end

-- Middle of a Num: its mean.
function NUM.mid(it) return it.mu end

-- Middle of a Sym: its mode.
function SYM.mid(it,    out)
  for _,k in ipairs(keys(it.has)) do
    if not out or it.has[k] > it.has[out] then out = k end end
  return out end

-- -- Tables --------------------------------------------------------------
-- Update a Sym, a Num or a Tbl with v; skips "?". Returns it.
function add(it, v) if v ~= "?" then it:add(v) end; return it end

-- Add many xs to it (a new Num, if none given).
function adds(xs, it)
  it = it or Num(); for x in iter(xs) do add(it, x) end; return it end

-- Mean of some numbers.
function mean(xs) return adds(xs).mu end

-- Median of some numbers; better than the mean, for skewed y values.
function med(xs) return sorted(xs)[1 + floor(#xs / 2)] end

-- Rows + cols. Names: Upper = Num; ends + or - = goal, ! class, X skip.
function Tbl(src,    it,names)
  src = iter(src); names = src()
  it = new(TBL, {rows={}, cols={names=names, all={}, x={}, y={}, goal={}}})
  for at,s in ipairs(names) do
    push(it.cols.all, s:find"^%u" and Num() or Sym())
    if not s:find"[-+!X]$" then push(it.cols.x, at) end
    if s:find"!$"          then it.cols.klass = at end
    if s:find"[-+]$"       then
      push(it.cols.y, at); it.cols.goal[at] = s:find"-$" and 0 or 1 end end
  return adds(src, it) end

-- Keep the row; update every column.
function TBL.add(it, row)
  push(it.rows, row)
  for at,col in ipairs(it.cols.all) do add(col, row[at]) end end

-- A new table with tbl's columns, holding rows.
function clone(tbl, rows) return adds(rows or {}, Tbl{tbl.cols.names}) end

-- -- Bins ----------------------------------------------------------------
-- List of {lo,hi}: up to `bins` equal-frequency bins, -BIG to BIG.
function discretize(xs, bins,    out,lo,was,v)
  bins = bins or 5
  xs = sorted(map(xs, function(x) if x ~= "?" then return x end end))
  out, lo, was = {}, -BIG, xs[1]
  for j = 1,bins - 1 do
    v = xs[1 + j * max(1, floor(#xs / bins))]
    if v and v ~= was then push(out, {lo,v}); lo, was = v, v end end
  push(out, {lo,BIG})
  return out end

-- List of {lo,hi}, for every bin of one column.
function colbins(tbl, at, bins,    col)
  col = tbl.cols.all[at]
  if col.is == SYM then
    return map(keys(col.has), function(x) return {x,x} end) end
  return discretize(map(tbl.rows, function(r) return r[at] end), bins) end

-- List of {at,lo,hi}, for every bin of every x column.
function xbins(tbl, bins,    out)
  out = {}
  for _,at in ipairs(tbl.cols.x) do
    for _,b in ipairs(colbins(tbl, at, bins)) do
      push(out, {at, b[1], b[2]}) end end
  return out end

-- True if x is the symbol lo, or lo <= x < hi. Unknowns are never in.
function within(x, lo, hi)
  if x  == "?" then return false end
  if lo == hi  then return x == lo end
  return lo <= x and x < hi end

-- The bins, and a function: row -> bins holding it (fast: few per column).
function index(tbl, bins,    bs,syms,nums)
  bs, syms, nums = xbins(tbl, bins), {}, {}
  for i,b in ipairs(bs) do
    if b[2] == b[3] then                          -- a name: look it up
      syms[b[1]] = syms[b[1]] or {}; syms[b[1]][b[2]] = i
    else                                          -- a range: find it
      nums[b[1]] = nums[b[1]] or {}; push(nums[b[1]], i) end end
  return bs, function(row,    out)
    out = {}
    for _,at in ipairs(tbl.cols.x) do
      if syms[at] then push(out, syms[at][row[at]]) end
      for _,i in ipairs(nums[at] or {}) do
        if within(row[at], bs[i][2], bs[i][3]) then push(out,i); break end
      end end
    return out end end

-- -- Distance ------------------------------------------------------------
-- Squash v to 0..1: the logistic of its z-score.
function norm(num, v)
  if v == "?" then return v end
  v = (v - num.mu) / (sd(num) + 1e-32)
  return 1 / (1 + exp(-1.7 * max(-3, min(3, v)))) end

-- Gap between two values of a column, 0..1; unknowns are far apart.
function gap(col, a, b)
  if a == b then return 0 end
  if a == "?" or b == "?" or col.is == SYM then return 1 end
  return abs(norm(col, a) - norm(col, b)) end

-- Combine a list of gaps into one distance, 0..1 (p=2: Euclidean).
function minkowski(xs, p,    d)
  p, d = p or 2, 0
  for _,x in ipairs(xs) do d = d + x ^ p end
  return (d / #xs) ^ (1 / p) end

-- Distance of row's y values to the ideal (0 if minimize, 1 if maximize).
function disty(tbl, row, p,    c)
  c = tbl.cols
  return minkowski(map(c.y, function(at)
    return abs(norm(c.all[at], row[at]) - c.goal[at]) end), p) end

-- A function: row -> 100 if as good as tbl's best row, 0 if average.
function win(tbl,    ds,lo,mu)
  ds = map(tbl.rows, function(r) return disty(tbl, r) end)
  lo, mu = sorted(ds)[1], mean(ds)
  return function(r)
    return 100 * (mu - disty(tbl, r)) / (mu - lo + 1e-32) end end

-- -- Tests ---------------------------------------------------------------
eg = {}

function eg.num() -- mean and sd match the textbook answer
  local num
  num = adds{2,4,4,4,5,5,7,9}
  print("  "..show(num))
  assert(num.n == 8 and round(num.mu,3) == 5 and round(sd(num),3) == 2.138)
end

function eg.sym() -- a Sym counts its symbols; "?" is skipped
  local sym
  sym = adds({"a","a","a","b","?"}, Sym())
  print("  "..show(sym.has))
  assert(show(sym.has) == "{:a 3 :b 1}") end

function eg.tbl() -- names say which columns are x, or y goals
  local name,tbl
  tbl = Tbl(csv(EG))
  name = function(at) return tbl.cols.names[at] end
  print("  x "..show(map(tbl.cols.x, name)))
  print("  y "..show(map(tbl.cols.y, name)))
  assert(#tbl.rows == 398 and #tbl.cols.x == 4)
  assert(show(tbl.cols.goal) == "{:6 0 :7 1 :8 1}") end

function eg.cuts() -- each bin starts where the last one ended
  local xs,bins
  xs = {"?"}; for i = 0,99 do push(xs, i) end
  bins = discretize(xs, 4)
  for _,b in ipairs(bins) do print("  "..b[1].." to "..b[2]) end
  assert(#bins == 4 and bins[1][1] == -BIG and bins[4][2] == BIG)
  for i = 2,4 do assert(bins[i][1] == bins[i-1][2]) end end

function eg.disty() -- show rows nearest, furthest from ideal
  local lt,tbl,d,rows
  tbl, d = Tbl(csv(EG)), {}
  lt = function(a,b) return d[a] < d[b] end
  for _,row in ipairs(tbl.rows) do d[row] = disty(tbl, row) end
  rows = sorted(tbl.rows, lt)
  for _,i in ipairs{1, 2, #rows-1, #rows} do
    print("  "..show(d[rows[i]]).." "..show(rows[i])) end
  assert(0 <= d[rows[1]] and d[rows[1]] < d[rows[#rows]])
  assert(d[rows[#rows]] <= 1) end

if (arg[0] or ""):find"data.lua" then
  cli({}, eg, "data : simplest data model: Num, Sym, tables of them") end

return _ENV
