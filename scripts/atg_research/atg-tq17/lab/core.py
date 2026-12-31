from pathlib import Path as P
import os,hashlib,csv,sys,json,re,math,itertools as it
import numpy as np
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
root=P(__file__).resolve().parents[1];data=root/'data';out=root/'tables';cache=root/'cache';model=root/'model'
for p in (out,cache,model):p.mkdir(exist_ok=True)
def read(f):
 with P(f).open(encoding='utf-8-sig')as j:return list(csv.DictReader(j))
def write(k,z,dir=out):
 with (dir/(k+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(z[0]),lineterminator='\n');w.writeheader();w.writerows(z)
def sha(p):
 h=hashlib.sha256()
 with P(p).open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
rows={int(t['i']):t for t in read(data/'inputs.csv')}
def ids(role=None):return [i for i,t in rows.items() if not role or t['role']==role]
def groups():
 return {'learn':ids('learn'),'select':ids('select'),'LB8':ids('eval')[:-1],'RA1':ids('eval')[-1:],'eval':ids('eval'),'LB21':[i for i,t in rows.items()if t['cfg']=='LB'],'RA5':[i for i,t in rows.items()if t['cfg']=='RA'],'L26':ids()}
def pct(i,x):return 100*x/int(rows[i]['whole_bits'])
def average(rr,name,cols,vals):
 results=[]
 for split,ii in groups().items():
  if not set(ii).issubset({int(t["i"]) for t in rr}):continue
  sets={}
  for t in rr:
   if int(t['i'])not in ii:continue
   k=tuple(t[c]for c in cols);sets.setdefault(k,[]).append(t)
  for k,u in sets.items():
   if not u:continue
   assert sorted(int(t['i'])for t in u)==sorted(ii),(split,k,len(u))
   results.append(dict(split=split,**dict(zip(cols,k)),n=len(ii),**{v:np.mean([float(t[v])for t in u])for v in vals}))
 if name:write(name,results)
 return results
def diag(w,h):return [(i,k-i)for k in range(w+h-1)for i in range(max(0,k-h+1),min(w-1,k)+1)]
@lru_cache(None)
def scan(w,h):return np.array([x+4*j+w*(y+4*k) for j,k in diag(w//4,h//4)for x,y in diag(4,4)],'i4')
def inv(q,V,H):
 y=np.clip((V.T@q+64)>>7,-32768,32767)
 return np.clip((y@H+512)>>10,-32768,32767)
def fwd(x,V,H):
 w,h=len(H),len(V);a=w.bit_length();b=h.bit_length()+5
 return ((V@((x@H.T+(1<<(a-1)))>>a))+(1<<(b-1)))>>b
@lru_cache(None)
def M(n):return np.load(data/'k.npz')['m'+str(int(n))].astype('i4')
def chunks(i):
 f=np.load(data/f'b{i}.npz')
 for k in f.files:
  if not k.startswith('m'):continue
  s=k[1:];a=f[k].astype('i4');h,w=map(int,s.split('_'))
  yield a,*[v.astype('i4')for v in f['v'+s]]
def lam(h):return .57*2.**((h[:,4]+.25)/3)
def step(h):return np.ldexp(h[:,9].astype(float),-h[:,10])
