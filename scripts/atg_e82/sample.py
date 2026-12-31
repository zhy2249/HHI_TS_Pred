from pathlib import Path
from time_decode import measure,cases
from bench import select
import subprocess,sys,array,bisect,collections,csv
r,d,app,prof=map(Path,sys.argv[1:])
d.mkdir(exist_ok=True,parents=True)
L=subprocess.check_output(['nm','-n','-S','-C',str(app)]).decode().splitlines()
symbols=[]
for l in L:
 p=l.split(None,3)
 if len(p)==4 and p[2] in 'tTwW':symbols.append((int(p[0],16),int(p[1],16),p[3]))
symbols.sort()
start=[z[0] for z in symbols]
cohort=[(n,len(md),a,b,md) for n,md,a,b in select(r,"short")] if (r/'inputs.json').exists() else cases(r,"short")
for tag,m in [('current',0),('e81',3)]:
 pc=d/(tag+'.pc')
 pc.write_bytes(b'')
 for k in range(4):
  for name,n,a,b,ref in cohort:
    measure(app,a if not m else b,m,ref,dict(LD_PRELOAD=str(prof.resolve()),E82_PC=str(pc.resolve())))
 arr=array.array('L');arr.frombytes(pc.read_bytes());n=len(arr)
 totals=collections.Counter()
 for z in arr:
    x,y,l=symbols[bisect.bisect_right(start,z)-1]
    totals[l if x<=z<x+y else 'outside']+=1
 print(tag,n,'samples',flush=True)
 with (d/(tag+'.csv')).open('w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['symbol','n','pct'])
    for l,c in totals.most_common():
        w.writerow([l,c,round(100*c/n,4)])
        if any(s in l for s in ('AtgPath::','decodeBin(','residual_coding_subblock(')):print(c,round(100*c/n,3),l[:80],flush=True)
