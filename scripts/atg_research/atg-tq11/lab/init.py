from pathlib import Path as P
import os,csv,hashlib,zipfile,json,numpy as np,collections
root=P(__file__).resolve().parents[1];data=root/'data';out=root/'tables'
def digest(a):return hashlib.sha256(a).hexdigest()
def sha(p):return digest(P(p).read_bytes())
def js(p):return json.loads(P(p).read_text())
def read(p):
 with P(p).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def write(t,z,dir=out):
 with (dir/(t+'.csv')).open('w')as f:
  w=csv.DictWriter(f,fieldnames=list(z[0]),lineterminator='\n');w.writeheader();w.writerows(z)
def source():return read(data/'cases.csv')
def ids(*roles):return [int(t['i'])for t in source()if t['role'] in roles]
def loadL(i,cols=None):
 with np.load(data/f'L{i}.npz',allow_pickle=False) as a:return {k:a[k]for k in (a.files if cols is None else cols.split())}
def sumc(z):return int(z.sum())/32768
def groups():
 return {'fit':ids('learn'),'dev':ids('select'),'held':ids('eval'),'CE':list(range(28)),'C':[int(t['i'])for t in source()[:28]if t['category']=='C'],'E':[int(t['i'])for t in source()[:28]if t['category']=='E'],'other':ids('extra')}
