from pathlib import Path
import math,os,re,hashlib,sys,csv,collections as co,statistics as st,json,shutil,subprocess,itertools,functools
root=Path(__file__).resolve().parents[1];t=root/'tables';meta=root/'meta';lab=root/'lab';work=root/'work';release=root/'release'
for path in [t,meta,work,release]:path.mkdir(exist_ok=True)
p=Path(os.getenv('P',root.parent));q=p/'e10-q2';nj=p/'e10-nj3';a=p/'e10-nj3-task-review';m=p/'e10-mixed/HHI_TS_pred';docs=m/'docs/experiments';directory=docs/'results/atg_e10_mixed'
e4=Path(os.getenv('E',str(Path.home()/'.codex/worktrees/atg-e4-ce/HHI_TS_pred')))
def loadfile(x):
 with x.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def get(n):return loadfile(t/(n+'.csv'))
def q2(n):return loadfile(q/'tables'/(n+'.csv'))
def nj3(n):return loadfile(nj/'tables'/(n+'.csv'))
def sha(x):
 h=hashlib.sha256()
 with x.open('rb')as f:
  for b in iter(lambda:f.read(2**21),b''):h.update(b)
 return h.hexdigest()
def save(n,z):
 if type(n)==str:n=t/(n+'.csv')
 z=list(z);w=n.with_suffix('.partial')
 with w.open('w',newline='')as f:
  u=csv.DictWriter(f,list(z[0]),lineterminator='\n');u.writeheader();u.writerows(z)
 w.replace(n)
def write(f,s):
 w=f.with_suffix('.partial');w.write_text(s);w.replace(f)
def idx(rows,*keys):
 d={tuple(r[k]for k in keys):r for r in rows};assert len(d)==len(rows);return d
def mean(z):return st.mean(list(z))
def lg(n):return (int(n)-1).bit_length()
def by(z,k):
 q=co.defaultdict(list)
 for r in z:q[k(r)].append(r)
 return q
def ctcs():
 return {r['case']:r for r in get('cases')}
families=['N01','N01','N03','N02','N02','N02','N07','N07','N09','N06','N04','N09','N09','N05','N08','N08','N09','N09','N08','N07']
def sparse():
 src=meta/'AtgE4Table.inc'
 assert sha(src)=='0010de20de7feda5177b883c8e20e37cb98ec7ac080b8578897a7823f5be7a87'
 data=src.read_text()
 read=lambda key:list(map(int,re.findall(r'\d+',data.split(key+'[')[1].split('{')[1].split('}')[0])))
 offs=read('offsets');rec=read('records');odds=read('odds')
 assert (len(offs),len(rec),len(odds))==(5448,7313,49664)
 z={}
 for loc,r in enumerate(rec):
  if r==0:continue
  key=(r>>8)-1;h=loc-offs[key];v=(r&127)-(r&128)
  c,j=divmod(key,4)
  assert 0<=c<1362 and 0<=h<2726 and h!=1 and v and (c,j,h)not in z
  z[c,j,h]=v
 assert len(z)==4608
 return z,odds
def fam():
 h={c:int(r['family'])for r in loadfile(meta/'syntax.csv')for c in range(int(r['first']),int(r['last'])+1)}
 assert len(h)==1362
 return [h[c] for c in range(1362)]

