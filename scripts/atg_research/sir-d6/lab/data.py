from pathlib import Path
from collections import defaultdict,Counter
from statistics import mean,median
import subprocess,csv,os,json,hashlib,re,sys
root=Path(__file__).resolve().parents[1];p=root.parent
d5=p/'sir-d5';m=p/'e10-mixed/HHI_TS_pred';docs=m/'docs/experiments';directory=docs/'results/atg_e10_mixed'
t=root/'tables';lab=root/'lab';work=root/'work';release=root/'release'
def sha(f):
 s=hashlib.sha256()
 with f.open('rb')as h:
  while b:=h.read(2**20):s.update(b)
 return s.hexdigest()
def read(path):return list(csv.DictReader(path.open()))
def load(tag):return read(t/(tag+'.csv'))
def save(k,rows):
 rows=list(rows);dest=t/(k+'.csv');temp=dest.with_suffix('.tmp')
 with temp.open('w')as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);h.flush();os.fsync(h.fileno())
 temp.replace(dest)
def put(path,txt):
 p0=path.with_suffix('.partial')
 with p0.open('w')as h:h.write(txt);h.flush();os.fsync(h.fileno())
 p0.replace(path)
def by(seq,k):
 d=defaultdict(list)
 for q in seq:d[k(q)].append(q)
 return d
def cohort(data,key,metric):
 return {c:mean(mean(metric(v)for v in z)for z in by([r for r in data if key(r)['cfg']==c],lambda r:key(r)['seq']).values())for c in ('LB','RA')}
def compile0(name,extra=[]):
 subprocess.run(['g++','-std=c++17','-O3','-march=native','-Wall',*extra,lab/(name+'.cpp'),'-o',work/name],check=True)
def prepare():
 orig=read(d5/'tables/bvi.csv');assert len(orig)==137 and len({r['seq']for r in orig})==29
 groups={'train':[],'select':[],'check':[]};meta=[]
 for a in orig:
  j=int(a['case'].split('_')[0]);k='check'if a['fold']=='dev'else 'select' if j in (5,9,13,26)else 'train'
  name=a['i'].zfill(3);rec=d5/'bvi'/name/'sample.rich'
  assert rec.stat().st_size==42*(int(a['regular'])+int(a['ep']))
  w=dict(i=a['i'],part=k,seq=a['seq'],cfg=a['cfg'],qp=a['qp'],bits=a['bits'],frames=a['frames'],regular=a['regular'],ep=a['ep'],source=a['source'],rich=a['rich'],extra=a['extra'])
  meta.append(w);groups[k].append(f"{a['i']} {j} {a['cfg']} {a['frames']} {a['bits']} {a['regular']} {a['ep']} ../sir-d5/bvi/{name}/sample.rich\n")
 assert all(len({a['part']for a in v})==1 for v in by(meta,lambda a:a['seq']).values())
 for k,v in groups.items():
  put(work/(k+'.txt'),''.join(v))
  z=[r for r in meta if r['part']==k];print(k,len(v),len({r['seq']for r in z}),sum(int(r['regular'])+int(r['ep'])for r in z))
 save('cohort',meta)
if __name__=='__main__':prepare()
