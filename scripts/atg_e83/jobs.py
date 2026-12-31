"""Short, predefined single-point runs only. No job submission."""
from pathlib import Path
import sys,json,concurrent.futures as cf,os
wd=Path(__file__).resolve().parent
sys.path.insert(0,str(wd.parent/'atg_e81'))
from point83 import run,sha
root,app=map(Path,sys.argv[1:3]);cfg=json.loads((wd/'cohort.json').read_text())
workers=int(sys.argv[3]);modes=[int(x) for x in sys.argv[4:]]
tasks=[]
for j,q in enumerate(cfg['qp']):
    for k in range(len(modes)):
        for i,(name,start) in enumerate(cfg['main']):
            tasks.append((name,start,q,modes[(i+j+k)%len(modes)]))
def do(x):
    name,start,q,m=x
    run(root/'native',app,name,start,cfg['frames'],q,m)
with cf.ThreadPoolExecutor(max_workers=workers) as pool:
    list(pool.map(do,tasks))
