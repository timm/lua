#!/usr/bin/env lua
-- vim: set et ts=2 sw=2 sts=2 cc=75 :
-- lib : tricks that know nothing about tables or settings
-- (c) 2027 Tim Menzies <timm@ieee.org>, MIT license
local _ENV = setmetatable({}, {__index = _G}) -- so defs need no "local"
if setfenv then setfenv(1, _ENV) end          -- the same trick, for 5.1

floor, unpack = math.floor, table.unpack or unpack

-- Make t an instance of mt; so t.is == mt.
function new(mt, t)
  mt.__index, mt.is = mt, mt; return setmetatable(t, mt) end

-- -- Text to data --------------------------------------------------------
-- String to number or bool, if it looks like one; else stripped.
function coerce(s)
  s = s:match"^%s*(.-)%s*$"
  if s == "True"  then return true  end
  if s == "False" then return false end
  return tonumber(s) or s end

-- Expand a leading ~.
function path(s)
  return (s:gsub("^~", function() return os.getenv"HOME" end)) end

-- Iterate over the non-blank lines of file f, as lists of coerced cells.
function csv(f,    lines)
  lines = io.lines(path(f))
  return function(    row)
    for line in lines do
      if line:find"%S" then
        row = {}
        for s in (line..","):gmatch"([^,]*)," do push(row, coerce(s)) end
        return row end end end end

-- -- Data to text --------------------------------------------------------
-- Round to n (default 2) places; whole numbers lose their ".0".
function round(x, n)
  if x % 1 == 0 then return floor(x) end
  n = 10 ^ (n or 2)
  x = floor(x * n + .5) / n
  return x % 1 == 0 and floor(x) or x end

-- Anything to string. Lists show as {a b}, other tables as {:k v}.
function show(x,    u)
  if type(x) == "number" then return tostring(round(x)) end
  if type(x) ~= "table"  then return tostring(x) end
  u = {}
  if x[1] ~= nil then u = map(x, show) else
    for k,v in pairs(x) do push(u, ":"..tostring(k).." "..show(v)) end
    table.sort(u) end
  return "{"..table.concat(u, " ").."}" end

-- -- Lists ---------------------------------------------------------------
-- Add x to the end of xs; return x.
function push(xs, x) xs[1+#xs] = x; return x end

-- Iterate over the items of a list; or, an iterator is left as is.
function iter(xs,    n)
  if type(xs) == "function" then return xs end
  n = 0; return function() n = n + 1; return xs[n] end end

-- List of f(x), for x in xs. Skips nils, so it also filters.
function map(xs, f,    u)
  u = {}; for _,x in ipairs(xs) do u[1+#u] = f(x) end; return u end

-- A sorted copy of xs; xs itself is left alone.
function sorted(xs, lt,    u)
  u = map(xs, function(x) return x end); table.sort(u, lt); return u end

-- Keys of t, sorted as strings (so 1 and "a" can mix).
function keys(t,    u)
  u = {}; for k in pairs(t) do push(u, k) end
  return sorted(u, function(a,b) return tostring(a) < tostring(b) end) end

-- True if x <= y; pass as `lt` to make `bisect` find the rightmost place.
function le(x, y) return x <= y end

-- True if x < y.
function lt(x, y) return x < y end

-- Leftmost place, from 1, in sorted `a` to insert x (or rightmost, if le).
function bisect(a, x, less,    lo,hi,mid)
  less, lo, hi = less or lt, 1, #a + 1
  while lo < hi do
    mid = floor((lo + hi) / 2)
    if less(a[mid], x) then lo = mid + 1 else hi = mid end end
  return lo end

-- -- Random --------------------------------------------------------------
-- Our own generator (Park-Miller), since math.random differs between Luas.
Seed = 1

-- Restart the random numbers. Nearby seeds start out alike: skip those.
function srand(n)
  Seed = 1 + floor(n) % 2147483646
  for _ = 1,10 do rand() end end

-- A float, 0 <= x < 1; or, given n, an integer 1..n.
function rand(n)
  Seed = (16807 * Seed) % 2147483647
  return n and 1 + floor(n * Seed / 2147483647) or Seed / 2147483647 end

-- A normal random number (Box-Muller).
function gauss(mu, sd)
  return mu + sd * (-2 * math.log(1 - rand()))^.5
                 * math.cos(2 * math.pi * rand()) end

-- A shuffled copy of xs; xs itself is left alone.
function shuffle(xs,    u,j)
  u = map(xs, function(x) return x end)
  for i = #u,2,-1 do j = rand(i); u[i],u[j] = u[j],u[i] end
  return u end

-- -- Experiments ---------------------------------------------------------
-- Iterate over (train,test) for each of `ways` folds, `repeats` times.
function xval(rows, repeats, ways,    seed,way)
  repeats, ways = repeats or 5, ways or 2
  seed, way = -1, ways
  return function(    train,test)
    way = way + 1
    if way > ways then
      seed, way = seed + 1, 1
      if seed >= repeats then return end
      srand(seed); rows = shuffle(rows) end
    train, test = {}, {}
    for n,row in ipairs(rows) do
      push((n - way) % ways == 0 and test or train, row) end
    return train, test end end

-- Print a sorted list of numbers, ten per line; then its quartiles.
function report(xs,    s)
  for i = 1,#xs,10 do
    s = ""
    for j = i,math.min(i+9, #xs) do s = s..("%4s"):format(show(xs[j])) end
    print(s) end
  s = "\n  n "..#xs
  for _,p in ipairs(#xs > 0 and {10,25,50,75} or {}) do
    s = s.." q"..p.." "..show(xs[1 + floor(#xs * p / 100)]) end
  print(s) end

-- Report, and return, sorted fn(file) for each csv under dir. Skips nils.
function many(fn, dir,    out,files)
  out, files = {}, io.popen('find "'..path(dir)..'" -name "*.csv" | sort')
  for file in files:lines() do
    push(out, fn(file)); io.stderr:write"."; io.stderr:flush() end
  files:close(); io.stderr:write"\n"
  table.sort(out); report(out)
  return out end

-- -- Control -------------------------------------------------------------
-- Settings, from the '  --key  text = default' lines of a help string.
function settings(doc,    t)
  t = {}
  for k,v in doc:gmatch"\n  %-%-([%w_]+)[^=\n]*=%s*(%S+)" do
    t[k] = coerce(v) end
  return t end

-- List of {name, comment} for each eg.name in a file, in file order.
function docs(file,    u,k)
  u = {}
  for line in io.lines(file) do
    k = line:match"^function eg%.([%w_]+)"
    if k then push(u, {k, line:match"%-%- (.*)" or ""}) end end
  return u end

-- Print the help text, then one line per test.
function help(doc)
  print(doc)
  for _,x in ipairs(docs(arg[0])) do
    print(("  --%-9s %s"):format(x[1], x[2])) end end

-- Run every test, in file order; bar moot, which is slow.
function all(eg)
  for _,x in ipairs(docs(arg[0])) do
    if x[1] ~= "moot" then print("\n# "..x[1]); eg[x[1]]() end end end

-- --x runs eg.x (--all: each, bar moot); --key value sets the.key; -h.
function cli(the, eg, doc,    todo,n,k)
  todo, n = #arg > 0 and arg or {"--h"}, 1
  while todo[n] do
    k = todo[n] == "-h" and "h" or todo[n]:match"^%-%-(.+)"
    if     k == "h"   then help(doc)
    elseif k == "all" then all(eg)
    elseif eg[k]      then eg[k]()
    elseif type(the[k]) == "boolean" then the[k] = not the[k]
    elseif the[k] ~= nil and todo[n+1] then
      n = n + 1; the[k] = coerce(todo[n])
    else print("unknown "..todo[n].." (try -h)"); os.exit(1) end
    n = n + 1 end end

-- -- Tests ---------------------------------------------------------------
EG = "~/gits/moot/optimize/misc/auto93.csv"      -- a small example file
eg = {}

function eg.coerce() -- strings become numbers, bools, or stripped
  local got
  got = map({"1", "2.5", "True", " a ", "?"}, coerce)
  print("  "..show(got))
  assert(got[1]==1 and got[2]==2.5 and got[3]==true)
  assert(got[4]=="a" and got[5]=="?" and coerce"False"==false) end

function eg.csv() -- csv numbers arrive as numbers
  local rows
  rows = {}; for row in csv(EG) do push(rows, row) end
  for i = 1,3 do print("  "..show(rows[i])) end
  assert(#rows == 399 and type(rows[2][1]) == "number") end

function eg.shuffle() -- same items; the original is unmoved
  local xs,ys
  srand(1)
  xs = {1,2,3,4,5,6,7,8,9,10}; ys = shuffle(xs)
  print("  "..show(xs)); print("  "..show(ys))
  assert(show(xs) == "{1 2 3 4 5 6 7 8 9 10}")
  assert(show(sorted(ys)) == show(xs) and show(ys) ~= show(xs)) end

function eg.bisect() -- finds leftmost place; or rightmost, if le
  local left,a,at
  a = {1,3,3,3,7}
  left = function(x) return bisect(a,x) end
  for _,x in ipairs{0,3,5,9} do
    print(("  %s in %s: leftmost %s, rightmost %s"):format(
          x, show(a), bisect(a,x), bisect(a,x,le))) end
  at = map({0,3,5,9}, left)
  assert(show(at) == "{1 2 5 6}" and bisect(a,3,le) == 5) end

function eg.xval() -- near-halves that hold every row once
  local xs,all,n
  xs, n = {}, 0; for i = 1,21 do push(xs, i) end
  for train,test in xval(xs, 5) do
    n = n + 1
    if n < 5 then
      print("  train "..#train.."  test "..#test.."  "..show(test)) end
    assert(math.abs(#train - #test) <= 1)
    all = sorted(train); for _,x in ipairs(test) do push(all, x) end
    assert(show(sorted(all)) == show(xs)) end
  assert(n == 10) end

function eg.settings() -- '  --key  text = default' is a setting
  local the
  the = settings("demo: a help string with two settings"..
                 "\n  --bins   how many bins   = 5"..
                 "\n  --file   where to look   = a.csv")
  print("  "..show(the))
  assert(the.bins == 5 and the.file == "a.csv") end

if (arg[0] or ""):find"lib.lua" then
  cli({}, eg, "lib : tricks that know nothing of tables or settings") end

return _ENV
