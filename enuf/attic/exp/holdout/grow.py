# Grow final/ (after pick.py), then name a small pilot. Learns nothing.
# Sources: tables in moot that no design run used, and more SE data.
# Left out: siblings of design data (Scrum*, pom3*, the big systems/*, and
# all_players, which are in the paper's Table 1), or over 100 inputs. Also,
# on Tim's advice: moot's Health data, FFM*, and tiny effort tables.
# Writes final/{opt,reg,cls}/*.csv, final/list.tsv, final/pilot.tsv.
# Usage: ~/.venvs/tabicl/bin/python grow.py
import os,sys,random
src=open("pick.py").read(); a=src.index("SEED,CAP"); b=src.index("# -- optimization")
WC=src[src.index('WC="'):].split('"')[1]
exec(src[src.index("import csv"):b])                 # save, oml, system, draw
os.chdir(os.path.dirname(os.path.abspath("grow.py")))
M=os.path.expanduser("~/gits/moot/")
old=[l.split("\t") for l in open("final/list.tsv").read().strip().split("\n")[1:]]
assert len(old)==87,"already grown?"
def moot(task,path,se):
  "copy a moot table, at most CAP rows"
  L=[l.strip() for l in open(M+path,errors="replace") if l.strip()]; h=[s.strip() for s in L[0].split(",")]; rows=L[1:]
  gs=[i for i,s in enumerate(h) if s[-1] in "+-!"]; xs=[s for s in h if s[-1] not in "+-!X"]; assert len(xs)<=100,(path,len(xs))
  rows=[r for r in rows if all(r.split(",")[i].strip()!="?" for i in gs)]
  if len(rows)>CAP: rows=random.Random(SEED).sample(rows,CAP)
  n=os.path.basename(path)[:-4]; open(f"final/{task}/{n}.csv","w").write("\n".join([",".join(h)]+rows)+"\n")
  k=len({r.split(",")[gs[0]].strip() for r in rows}) if task=="cls" else len(gs)
  LIST.append((task,"SE" if se else "non-SE",n,len(rows),len(xs),k,"moot")); print(*LIST[-1],sep="\t",flush=True)
# -- SE --------------------------------------------------------------------
for n in"jm1 kc1 kc2 pc1 pc3 pc4".split(): moot("cls",f"classify/{n}.csv",True)
for n in"flight ground osp osp2".split(): moot("opt",f"optimize/process/xomo_{n}.csv",True)
moot("opt","optimize/binary_config/billing10k.csv",True)
d=pd.read_csv(os.path.expanduser("~/gits/timm/misc/sh/data/china.csv")); d.columns=[c.strip(":") for c in d]
save("reg","china_effort",d[["AFP","Input","Output","Enquiry","File","Interface","Added","Changed","Deleted","Resource","DevType","Effort"]],{"Effort":"-"},True,"PROMISE")   # not N_effort, PDR*: these are effort, restated
g=lambda i:fetch_openml(data_id=i,as_frame=True,parser="liac-arff").frame
d=g(1047).drop(columns="ID"); d["Effort"]=pd.to_numeric(d["Effort"]); save("reg","usp05_effort",d,{"Effort":"-"},True,"openml:1047")
for s in("xz","lrzip","z3"):                         # workloads not used above
  d=system(s); w=draw(set(d.workload)-set(draw(set(d.workload),2)),1)[0]; e=d[d.workload==w]
  drop=[c for c in("workload","partition","kernel-time","user-time","avg-resident-set-size","avg-mem-use","max-resident-set-size") if c in e]
  save("reg",f"{s}_"+re.sub(r"\W+","_",w)[:16],e.drop(columns=drop),{"time":"-"},True,"AI-4-SE")
# -- not SE ----------------------------------------------------------------
for n in draw("""kr.vs.kp mushroom nursery phoneme page.blocks pendigits letter optdigits satimage segment spambase vowel
  waveform5000 wilt wall-robot-navigation steel-plates-fault qsar-biodeg ozone-level-8hr banknote-authentication
  texture GesturePhaseSegmentationProcessed PhishingWebsites jungle_chess_2pcs_raw_endgame_complete""".split(),10): moot("cls",f"classify/{n}.csv",False)
had={l[6] for l in old}
for i in[41021,44957,44958,44959,44960,44962,44963,44964,44969,44970,44973,44975,44976,44979,44983,44984,44987,44989,44990,44992,44993,44994,45012,45402,46907,46928,46931]:
  if f"openml:{i}" not in had: oml("reg",i)
for p in"financial_data/BankChurners financial_data/Loan financial_data/home_data_for_ml_course".split(): moot("opt",f"optimize/{p}.csv",False)
# -- list, then pilot: per task, 3 SE + 3 not; one each of small, mid, big --
ALL=old+[list(map(str,r)) for r in LIST]; assert len({(r[0],r[2]) for r in ALL})==len(ALL)
R=random.Random(SEED); pilot=[]
for t in("cls","reg","opt"):
  for k in("SE","non-SE"):
    L=sorted([r for r in ALL if r[:2]==[t,k]],key=lambda r:(int(r[3])*int(r[4]),r[2])); n=len(L)
    pilot+=[R.choice(L[i*n//3:(i+1)*n//3]) for i in range(3)]
top="task\tkind\tname\trows\tinputs\tgoals_or_classes\tsource\n"
open("final/pilot.tsv","w").write(top+"".join("\t".join(r)+"\n" for r in pilot))
open("final/list.tsv","w").write(top+"".join("\t".join(r)+"\n" for r in ALL if r not in pilot))
