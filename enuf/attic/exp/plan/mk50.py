# Copy in/ to DIR/in, but with 50 labels: the same 45, plus the next five
# training rows.  Usage: python3 mk50.py DIR   (then run, then mk.py judge)
import json,glob,os,sys
D=sys.argv[1]; os.makedirs(D+"/in",exist_ok=True); os.makedirs(D+"/out",exist_ok=True); s=lambda a:" ".join(str(i+1) for i in a)
for f in glob.glob(os.path.dirname(os.path.abspath(__file__))+"/in/*.json"):
  F=json.load(open(f)); b=os.path.basename(f)[:-5]; out=[open(f[:-5]+".txt").readline().strip()]
  for q in F: q["rnd"]=q["train"][:50]; out.append("rnd\t"+s(q["rnd"])+"\t"+s(q["todo"]))
  json.dump(F,open(f"{D}/in/{b}.json","w")); open(f"{D}/in/{b}.txt","w").write("\n".join(out)+"\n")
