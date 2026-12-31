from pathlib import Path as P
import numpy as np,itertools as it,json,csv,hashlib,os
F=P(__file__).resolve().parents[1];data=F/'data';out=F/'tables'
def read(p):
 with open(p,encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def save(key,t,dir=out):
 with open(dir/(key+'.csv'),'w')as f:
  cw=csv.DictWriter(f,fieldnames=list(t[0]),lineterminator='\n')
  cw.writeheader();cw.writerows(t)
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb')as f:
  for b in iter(lambda:f.read(1<<21),b''):h.update(b)
 return h.hexdigest()
def js(p):return json.loads(P(p).read_text())
def scan4():
 return [(k-x,x)for k in range(7)for x in range(max(0,k-3),min(4,k+1))]
def dct(n):
 j=np.arange(n);c=np.cos(np.pi/n*j[:,None]*(j+.5))*np.sqrt(2/n);c[0]=np.sqrt(1/n);return c
def proj(X,h,w):
 a=(dct(h)[:4]@X.reshape(-1,h,w)@dct(w)[:4].T)*(32/np.sqrt(h*w))
 y,x=zip(*scan4());return a[:,y,x]
def points():return read(data/'cases.csv')
def dataset(i):
 with np.load(data/f'v{i}.npz',allow_pickle=False)as q:return {k:q[k]for k in q}
def ids(*roles):return [int(q['i'])for q in points()if q['role']in roles]
def ratekeys(m,j,l,In,activity):
 return ((In*4+np.searchsorted([0,3,15],j))*5+np.searchsorted([0,1,3,7],activity))*2+(j==l)
