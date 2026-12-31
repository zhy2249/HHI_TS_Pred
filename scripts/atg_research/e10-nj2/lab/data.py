from core import *
import numpy as np,math,zlib
Y=p/'e10-r1-splitflag';X=p/'e10-r1-split';E=p/'e10-r0123';S=p/'e10-st2';M0=p/'e10-ma1'
origin=X/'HHI';lib=origin/'source/Lib';inl=(lib/'CommonLib/E10Models.inl').read_text()
release=root/'release';W0=rd(E/'metadata/bvi.json')
def get(k):return rows(tables/(k+'.csv'))
def oldtab(k):return rows(Y/'tables'/(k+'.csv'))
def fd(k):return rows(X/'tables'/(k+'.csv'))
def idx(rows0,*keys):
 a={tuple(r[k] for k in keys):r for r in rows0};assert len(a)==len(rows0);return a
tests={r['case']:r for r in oldtab('cases')}
cfgs=('LB','RA');sets=('main','hold','extra');roles=['SplitFlag','SplitQtFlag','SplitHvFlag','Split12Flag']
def sourcepaths(k):
 if k in W0:
  f=W0[k];return Path(f['file']),f['md5'],None
 t=tests[k]
 if t['window']!='hold':
  m=in0[k];return Path(m['file']),m['md5'],S/'traces'/k/'events.dat'
 ev=p/'e10-n1v5/hold'/k/'events.dat'
 if not ev.is_file():ev=S/'traces'/k/'events.dat'
 folder=Path.home()/'.codex/worktrees'
 if t['cfg']=='RA':
  y=folder/'ts-r85/HHI_TS_pred/runs/ts_r85/points'/k/'reference'
  y=y/rd(y/'ok.json')['attempt'];f=y/'stream.bin'
 else:
  y=folder/('atg-e9-lab/HHI_TS_pred/runs/atg_e9_20261217/ce/data' if t['seq']=='BasketballDrill'else'atg-e85-model/HHI_TS_pred/runs/atg_e85_20261216/data')/k;f=y/'input.bin'
 lg=y/'encode.log'
 if not lg.is_file():lg=y/'encoder.log'
 assert sha(lg)==t['log'];return f,re.findall(r'\[MD5:([\w,]+)\]',lg.read_text()),ev
in0=rd(S/'metadata/inputs.json')
def banks(k):return (X if tests[k]['window']=='main' else Y)/'work'/k/'banks.dat'
def extract(tag,g):
 a=inl.split('State::'+tag+'(',1)[1].split('case '+str(g)+':',1)[1].split('case '+str(g+1)+':',1)[0];return a
def tables0(g):
 at=extract('temporal',g);bt=extract('request',g);ct=extract('additive',g)
 def bb(s):return [(int(j),1<<int(i),addr)for i,j,addr in re.findall(r'part<(\d+)>\((\d+),(.*)\);',s)]
 b=bb(bt);bs=bb(extract('limited',g))
 assert b[:len(bs)]==bs
 a=[(int(j),1,addr)for j,addr in re.findall(r'weights\[(\d+)\]\[(.+)\];',at)]
 c=[(int(j),int(i),addr)for i,j,addr in re.findall(r'weight<(\d+)>\((\d+), (.*)\);',ct)]
 assert (len(a),len(b),len(c),len(bs))==((20,16,26,8)if g else(20,32,30,16))
 return a,b,c
meta0=[tables0(g)for g in (0,1)]
weights=[];units=[];centers=[];address=[];names=[];ntrail=[]
for i,(key,name,num)in enumerate(zip('ABC',['vrm','w1','joint4'],[40,48,56])):
 f=X/f'models/bvi{i+1}.inl'
 assert sha(f)==fd('frozen')[i]['model']
 data=f.read_text().split(' '+name+'[',1)[1].split('{\n',1)[1].split('};',1)[0]
 a=np.array([list(map(int,t.strip().strip(',').strip('{}').split(',')))for t in data.strip().splitlines()[:num]],dtype=np.int16)
 if i!=0:a=np.hstack([a&15,a>>4])
 assert a.shape==(num,64)
 for g in range(2):
  trails=set(re.findall(r'q(\d+)=.*?trail\.',extract('request',g)))
  for j,scale,s in meta0[g][i]:
   names.append(key+f'{j:02d}');weights.append(a[j]);units.append(scale);address.append(s)
   ntrail.append(bool(i==1 and trails.intersection(re.findall(r'q(\d+)',s))))
weights=np.array(weights);units=np.array(units);vals=weights*units[:,None];centers=np.zeros(144)
for lo,hi,bias in ((40,56,230),(56,72,168),(72,80,152),(80,88,116),(88,118,495),(118,144,423)):
 u=vals[lo:hi].mean(1);centers[lo:hi]=u+(bias-u.sum())/(hi-lo)
banks0=[(set(range(20)),set(range(40,72)),set(range(88,118))),(set(range(20,40)),set(range(72,88)),set(range(118,144)))]
codes={t:i for i,t in enumerate(names)}
def keystr(keys):return ' '.join(names[i]for i in sorted(keys))
def parse(keys):return {codes[v0]for v0 in keys.split()}
def index0(g):
 x=np.full(144,-1,dtype=int)
 for v1,j in zip(banks0[g],(0,20,52)):x[sorted(v1)]=np.arange(j,j+len(v1))
 return x
pos=[index0(q)for q in [0,1]]
def center(m):
 return tuple(int(math.floor(sum(centers[i]for i in sorted(m)if lo<=i<hi)+0.5)) for lo,hi in ((40,56),(56,72),(72,80),(80,88),(88,144)))
def path(k):return root/'work'/k
wire=np.dtype([('code','<u2'),('raw','<u2'),('ref','<u2',(3,)),('adr','u1',(82,))]);assert wire.itemsize==92
def matrix(k):return np.memmap(path(k)/'n1.dat',dtype=wire,mode='r')
def setup():
 write(tables/'inventory.csv',[dict(name=q,idx=j,bank=q[0],section=int(j in set.union(*banks0[1])),scale=units[j],bits=(8 if j<40 else 4),zero=round(centers[j],8),trail=int(ntrail[j]),pred=address[j],digest=hashlib.sha256(weights[j].astype('i1').tobytes()).hexdigest()) for j,q in enumerate(names)])
 write(tables/'sources.csv',fd('frozen'))
 print('loaded',len(names),[len(v)for m in banks0 for v in m],keystr({i for i in range(144)if ntrail[i]}))
if __name__=='__main__':setup()
