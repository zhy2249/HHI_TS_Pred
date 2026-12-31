from core import *
from pack import count,signal,payload
import numpy as np,math
X=p/'e10-r1-split';E=p/'e10-r0123';A=p/'e10-ma1';S=p/'e10-st2'
lib=X/'HHI/source/Lib'
M=(lib/'CommonLib/E10Models.inl').read_text()
def seg(a,b):return M.split('State::'+a+'(',1)[1].split('case 0:',1)[1].split('case 1:',1)[0].split(b)[0]
ta=seg('temporal','break;')
tb=seg('request','return project')
ts=seg('limited','return project')
tc=seg('additive','return finish')
def pieces(txt):
 return [(int(i),int(j),s) for j,i,s in re.findall(r'part<(\d+)>\((\d+),(.*)\);',txt)]
assert pieces(tb)[:16]==pieces(ts)
ad=[r for r in re.findall(r'delta \+= weights\[\d+\]\[(.+)\];',ta)]+[s for i,j,s in pieces(tb)]+[r for r in re.findall(r'weight<\d+>\(\d+, (.*)\);',tc)]
assert len(ad)==82
sc=np.array([1]*20+[1<<s for j,s,z in pieces(tb)]+list(map(int,re.findall(r'weight<(\d+)>',tc))),dtype=np.int16)
assert len(sc)==82
def loadTables():
 data=[]
 for g,name,n in [(1,'vrm',20),(2,'w1',32),(3,'joint4',30)]:
  txt=(X/f'models/bvi{g}.inl').read_text()
  assert sha(X/f'models/bvi{g}.inl')==rows(X/'tables/frozen.csv')[g-1]['model']
  a=txt.split(' '+name+'[',1)[1].split('{\n',1)[1].split('};',1)[0]
  w=np.array([list(map(int,t.strip().strip(',').strip('{}').split(',')))for t in a.strip().splitlines()[:n]],dtype=np.int16)
  if g!=1:w=np.hstack([w&15,w>>4])
  assert w.shape==(n,64)
  data.append(w)
 return np.vstack(data)
w=loadTables();v=w*sc[:,None]
# Canonical splitting of the known total offset using only table literals.
center=np.zeros(82)
for s,t,offset in [(20,36,230),(36,52,168),(52,82,495)]:
 u=v[s:t].mean(axis=1);center[s:t]=u+(offset-u.sum())/(t-s)
def bias(mask):
 x=np.array([int(k in mask) for k in range(82)])
 return tuple(int(math.floor(np.dot(x[a:b],center[a:b])+.5)) for a,b in ((20,36),(36,52),(52,82)))
names=[t+str(i).zfill(2) for t,k in zip('ABC',[20,32,30]) for i in range(k)]
ai=set(range(20));bi=set(range(20,52));ci=set(range(52,82))
def trail(i):return i in bi and any(int(z) in (241,257,258,267,268,281,287,306,328,332) for z in re.findall(r'q(\d+)',ad[i]))
def fixed(key):return {names.index(t) for t in key.split()}
def list0(m):return ' '.join(names[j] for j in sorted(m))
def idx(y,*keys):
 u={tuple(a[k] for k in keys):a for a in y};assert len(u)==len(y);return u
def get(f):return rows(tables/(f+'.csv'))
def fd(f):return rows(X/'tables'/(f+'.csv'))
def cmd(args,tag):return run(args,root/'log',tag)
def dump():
 write(tables/'inventory.csv',[dict(code=names[i],index=i,step=int(sc[i]),bits=8 if i<20 else 4,offset=round(float(center[i]),6),trail=int(trail(i)),conditional='inter' if i<20 else 'long' if 36<=i<52 else 'all',address=ad[i],sha=hashlib.sha256(w[i].astype('i1').tobytes()).hexdigest()) for i in range(82)])
 put(meta/'weights.h','static constexpr int16_t cell[82][64]={\n'+',\n'.join('{'+','.join(map(str,s))+'}' for s in v)+'\n};\n')
if __name__=='__main__':dump();print('Loaded',len(w),bias(bi|ci),[names[i]for i in bi if trail(i)],list(map(int,sc)))
