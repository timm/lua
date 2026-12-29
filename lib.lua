-- lib.lua : utilities + stats for ezr.lua.
local lib={}

function lib.new(mt, t)
  mt.__index=mt
  return setmetatable(t, mt) end

function lib.push(t,x) t[1+#t]=x; return x end
function lib.sort(t,f) table.sort(t,f); return t end

function lib.keysort(t, key)
  return lib.sort(t, function(a,b)
    return key(a)<key(b) end) end

function lib.map(t, fn,    u)
  u={}
  for k,v in pairs(t) do u[1+#u]=fn(v,k) end
  return u end

function lib.kap(t, fn,    u)
  u={}
  for k,v in pairs(t) do u[1+#u]=fn(k,v) end
  return u end

function lib.keys(t,    u)
  u={}
  for k,_ in pairs(t) do u[1+#u]=k end
  return u end

function lib.filter(t, p,    u)
  u={}
  for _,v in ipairs(t) do
    if p(v) then u[1+#u]=v end end
  return u end

function lib.sum(t, fn,    n)
  n=0
  for _,x in ipairs(t) do n=n+fn(x) end
  return n end

function lib.slice(t, lo, hi, step,    u)
  u={}
  for i=(lo or 1),(hi or #t),(step or 1) do
    u[1+#u]=t[i] end
  return u end

function lib.shuffle(t,    j)
  for i=#t,2,-1 do
    j=math.random(i); t[i],t[j]=t[j],t[i] end
  return t end

function lib.bisect(t, x,    lo,hi,m)
  lo,hi=1,#t
  while lo<=hi do
    m=(lo+hi)//2
    if t[m]<=x then lo=m+1 else hi=m-1 end end
  return lo-1 end

function lib.thing(s)
  return s=="true" or
    (s~="false" and (tonumber(s) or s)) end

lib.fmt=string.format

function lib.o(x,    u)
  if type(x)~="table" then
    if math.type(x)=="float" then
      return lib.fmt("%.2f", x) end
    return tostring(x) end
  u=lib.kap(x, function(k,v)
    if type(k)=="number" then return lib.o(v) end
    return k.."="..lib.o(v) end)
  return "{"..table.concat(lib.sort(u),", ").."}" end

function lib.csv(src,    f)
  f=io.open(src)
  return function(    s,t)
    s=f:read()
    if not s then f:close(); return end
    t={}
    for x in s:gmatch"[^,]+" do
      lib.push(t, lib.thing(x:match"^%s*(.-)%s*$")) end
    return t end end

function lib.weibull(k, lam)
  return lam*(-math.log(1-math.random()))^(1/k) end

-- ## Stats
function lib.welford(n, mu, m2, v, w,    err)
  w = w or 1
  if w<0 and n<=1 then return 0,0,0 end
  n   = n + w
  err = v - mu
  mu  = mu + w*err/n
  m2  = m2 + w*err*(v - mu)
  return n, mu, m2 end

function lib.sd(n, m2)
  return n<=1 and 0 or
    (math.max(0,m2)/(n-1))^0.5 end

function lib.summary(xs,    n,mu,m2)
  n,mu,m2 = 0,0,0
  for _,v in ipairs(xs) do
    n,mu,m2 = lib.welford(n, mu, m2, v) end
  return mu, lib.sd(n, m2) end

function lib.cliffsDelta(xs, ys,    n,m,ngt,nlt)
  n,m,ngt,nlt = #xs,#ys,0,0
  for _,v in ipairs(xs) do
    ngt = ngt + lib.bisect(ys, v)
    nlt = nlt + (m - lib.bisect(ys, v+1e-32)) end
  return math.abs(ngt-nlt)/(n*m) end

function lib.ks(xs, ys,    n,m,d,gap)
  n,m,d = #xs,#ys,0
  gap=function(v)
    return math.abs(
      lib.bisect(xs,v)/n - lib.bisect(ys,v)/m) end
  for _,v in ipairs(xs) do d=math.max(d, gap(v)) end
  for _,v in ipairs(ys) do d=math.max(d, gap(v)) end
  return d end

function lib.same(xs, ys, eps, cliffs, ksconf,   n,m)
  xs,ys = lib.sort(xs), lib.sort(ys)
  n,m = #xs,#ys
  if math.abs(xs[n//2+1]-ys[m//2+1])<=eps then
    return true end
  if lib.cliffsDelta(xs,ys)>cliffs then return false end
  return lib.ks(xs,ys) <= ksconf*((n+m)/(n*m))^0.5 end

function lib.bestRanks(dict, eps, cliffs, ksconf,
                       out, names, rows, sd0)
  out = {}
  names = lib.keysort(lib.keys(dict),
    function(a) return (lib.summary(dict[a])) end)
  rows = dict[names[1]]
  _, sd0 = lib.summary(rows)
  eps = sd0 * eps
  out[1] = {name=names[1], mid=(lib.summary(rows))}
  for n = 2, #names do
    if not lib.same(rows, dict[names[n]], eps,
                    cliffs, ksconf) then break end
    out[#out+1] = {name=names[n],
                   mid=(lib.summary(dict[names[n]]))} end
  return out end

-- ## CLI / runner
function lib.cli(the, help)
  for k,v in help:gmatch"([%w_]+)%s*=%s*([^%s]+)" do
    the[k]=lib.thing(v) end
  for n=1,#arg do
    for k,_ in pairs(the) do
      if arg[n]=="-"..k:sub(1,1) then
        the[k]=lib.thing(arg[n+1] or "") end end end
  return the end

function lib.run(the, eg)
  for n=1,#arg do
    if eg[arg[n]] then
      math.randomseed(the.seed)
      eg[arg[n]]() end end end

function lib.rogues(b4)
  for k,_ in pairs(_ENV) do
    if not b4[k] and k:match"^[a-z]" then
      print("rogue: "..k) end end end

return lib
