# Check the shape of every table in final/. Learns nothing, scores nothing.
import sys,os,glob,collections; sys.path.insert(0,os.path.expanduser("~/gits/timm/lua/enuf"))
from enuf import read
listed={l.split("\t")[2] for p in("list","pilot") for l in open(f"final/{p}.tsv")}; n=collections.Counter()
for f in sorted(glob.glob("final/*/*.csv")):
  task,name=f.split("/")[1:]; t=read(f); bad=[]; w=len(t.names); g=[i for i,s in enumerate(t.names) if s[-1] in "+-!"]
  if any(len(r)!=w for r in t.rows): bad.append("ragged")
  if len(t.x)+len(g)!=w: bad.append("skipped columns")
  for i in range(w):
    if t.names[i][0].isupper() and any(type(r[i]) is str and r[i]!="?" for r in t.rows): bad.append("text in number column "+t.names[i])
  if any(r[i]=="?" for r in t.rows for i in g): bad.append("unknown goal")
  vals=collections.Counter(r[g[0]] for r in t.rows); num=[t.names[i][0].isupper() for i in g]
  ok={"cls":len(g)==1 and not num[0] and len(vals)>1,"reg":len(g)==1 and num[0] and t.names[g[0]][-1] in "!-","opt":len(g)>1 and all(num) and all(t.names[i][-1] in "+-" for i in g)}[task]
  if not ok: bad.append("goals wrong: "+str([t.names[i] for i in g]))
  if name[:-4] not in listed: bad.append("not in list")
  n[task]+=1; note=f"rarest class has {min(vals.values())} rows" if task=="cls" and min(vals.values())<25 else ""
  if bad or note: print(task,name,len(t.rows),bad or "",note)
print(dict(n),"listed",len(listed)-1)
