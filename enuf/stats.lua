#!/usr/bin/env lua
-- vim: set et ts=2 sw=2 sts=2 cc=75 :
local _ENV = setmetatable({}, {__index = require"lib"})
if setfenv then setfenv(1, _ENV) end

help = [[
stats : say when two lists of numbers are too alike to tell apart;
        rank many lists; score a ranking against the truth.
(c) 2027 Tim Menzies <timm@ieee.org>, MIT license

USAGE: lua stats.lua [OPTIONS] [COMMANDS]     (read left to right)

OPTIONS:
  --cliff   small effect, for Cliff's delta       = 0.195
  --conf    95% confidence, Kolmogorov-Smirnov    = 1.36

COMMANDS:]]

abs, max = math.abs, math.max
the = settings(help)

-- -- Same ----------------------------------------------------------------
-- Cliff's delta, 0..1: how one-sided are x,y pairs? Needs sorted lists.
function cliffs(xs, ys,    d)
  d = 0
  for _,x in ipairs(xs) do
    d = d + bisect(ys, x) + bisect(ys, x, le) - 2 - #ys end
  return abs(d) / (#xs * #ys) end

-- Kolmogorov-Smirnov: largest gap between the cdfs of two sorted lists.
function ks(xs, ys,    n,m,d)
  n, m, d = #xs, #ys, 0
  for _,vs in ipairs{xs, ys} do
    for _,v in ipairs(vs) do
      d = max(d, abs((bisect(xs, v, le) - 1) / n -
                     (bisect(ys, v, le) - 1) / m)) end end
  return d / ((n + m) / (n * m)) ^ .5 end

-- True if the difference is small (cliffs) or not significant (ks).
function same(xs, ys, cliff, conf)
  xs, ys = sorted(xs), sorted(ys)
  return cliffs(xs, ys) <= (cliff or the.cliff) or
         ks(xs, ys)     <= (conf  or the.conf) end

-- -- Rank ----------------------------------------------------------------
-- {name=rank} for {name=numbers}; 1 = lowest median; `same` lists tie.
function rank(d, cliff, conf,    out,pool,r,mid,names)
  out, pool, r, mid, names = {}, {}, 1, {}, keys(d)
  for n,k in ipairs(names) do
    mid[k] = {sorted(d[k])[1 + floor(#d[k] / 2)], n} end
  table.sort(names, function(a,b)
    a, b = mid[a], mid[b]
    return a[1] < b[1] or a[1] == b[1] and a[2] < b[2] end)
  for _,k in ipairs(names) do
    if #pool > 0 and not same(pool, d[k], cliff, conf) then
      r, pool = r + 1, {} end
    for _,x in ipairs(d[k]) do push(pool, x) end
    out[k] = r end
  return out end

-- Chance a wanted item outscores an unwanted; list of {score, wanted}.
function auc(xs,    yes,no,n)
  yes = map(xs, function(x) if x[2] then return x[1] end end)
  no  = sorted(map(xs, function(x) if not x[2] then return x[1] end end))
  n   = 0                                                  -- ties: half
  for _,s in ipairs(yes) do n = n + bisect(no,s) + bisect(no,s,le) - 2 end
  return n / (2 * #yes * #no + 1e-32) end

-- -- Tests ---------------------------------------------------------------
eg = {}

-- List of n random normals.
function normals(n, mu, sd,    u)
  u = {}; for _ = 1,n do push(u, gauss(mu, sd)) end; return u end

function eg.same() -- same as a noisy copy; not a shifted one
  local noise,shift,a,near,far
  srand(1)
  noise = function(x) return x + gauss(0, .1) end
  shift = function(x) return x + 3 end
  a = normals(50, 10, 2)
  near, far = map(a, noise), map(a, shift)
  print("  near "..show(same(a, near)).."  far "..show(same(a, far)))
  assert(same(a, a) and same(a, near) and not same(a, far)) end

function eg.rank() -- four treatments, two of them alike: three ranks
  local d
  srand(1)
  d = {a=normals(50,10,1),   b=normals(50,10.1,1),
       c=normals(50,15,1),   d=normals(50,20,1)}
  print("  "..show(rank(d)))
  assert(show(rank(d)) == "{:a 1 :b 1 :c 2 :d 3}") end

function eg.auc() -- perfect ranking = 1, reversed = 0, ties = .5
  local flip,tie,xs
  flip = function(x) return {-x[1], x[2]} end
  tie  = function(x) return {1, x[2]} end
  xs = {}; for s = 0,9 do push(xs, {s, s > 5}) end
  print("  "..show(auc(xs)))
  assert(auc(xs) == 1)
  assert(auc(map(xs,flip)) == 0 and auc(map(xs,tie)) == .5) end

if (arg[0] or ""):find"stats.lua" then cli(the, eg, help) end

return _ENV
