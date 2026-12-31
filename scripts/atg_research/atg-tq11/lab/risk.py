from layers import *
import ctypes as ct
from concurrent.futures import ProcessPoolExecutor
lib=ct.CDLL(str(root/'lab/shelf.so'));lib.generate.restype=None
lib.generate.argtypes=[ct.c_int]*5+[ct.c_double]*2+[ct.c_void_p]*5
lut=np.load(data/'lut.npy')
def train(typ,T=28,depth=5,limit=20000,name='all',rate=.32,reg=7.):
 bank=[]
 for i in ids('learn'):
  with np.load(cache/f'bank{typ}{i}.npz')as a:
   x=a['X'];y=a['Y'];r=a['R'];names=a['names'].tolist()
   rng=np.random.default_rng(7123+i);ind=rng.choice(len(y),min(limit,len(y)),replace=False)
   bank.append((x[:,ind],y[ind],r[ind]))
 X,Y,R=[np.ascontiguousarray(np.concatenate(k,axis=-1))for k in zip(*bank)]
 assert X.dtype==Y.dtype=='u1'and R.dtype=='u2'and X.max()<64
 if name=='lite':
  avoid=set('fill near area B high live type0 type1 sil dm shape rel coverage power front slab j QT r f n'.split())
  if typ!='A':avoid-=set(['r','f','n'])
  ix=[j for j,k in enumerate(names)if k not in avoid];names=[names[j] for j in ix];X=X[ix].copy()
 rules=np.empty((T,depth,2),'i4');steps=np.empty((T,2**depth),'i4')
 lib.generate(len(Y),len(X),64,T,depth,rate,reg,*[k.ctypes.data for k in [X,Y,R,rules,steps]])
 np.savez(cache/f'model_{name}_{typ}.npz',rules=rules,steps=steps,names=names)
 print(typ,len(Y),len(names),flush=True)
def model(typ,name='all'):
 with np.load(cache/f'model_{name}_{typ}.npz')as f:return f['rules'],f['steps'],f['names'].tolist()
def bank(i,typ,cached=True):
 if not cached:return mk(i,typ)
 with np.load(cache/f'bank{typ}{i}.npz')as z:return dict(zip(z['names'].tolist(),z['X'])),z['Y'],z['R']
def scores(f,rule):
 u,v,n=rule
 z=np.zeros(len(next(iter(f.values()))),'i4')
 for tests,step in zip(u,v):
  key=0
  for col,threshold in tests:key=key*2+(f[n[col]]>threshold)
  z+=step[key];yield z
def predict(R,z,w=1.):
 ratio=np.exp2((w/32)*z);a=(2*R.astype(float)+1)*ratio
 return (512*a/(a+1023-2*R)).astype(int).clip(0,511)
def run(job):
 typ,tag=job;train(typ,name=tag);Z=model(typ,tag);outv=[]
 for i in ids('learn','select'):
  f,y,r=bank(i,typ);B=int(source()[i]['bits'])
  for j,z in enumerate(scores(f,Z),1):
   if j not in [4,8,16,28]:continue
   for w in (.625,1):
    gain=100./B*(lut[r,y]-lut[predict(r,z,w),y]).sum()/32768
    outv.append(dict(i=i,kind=typ,tag=tag,depth=j,amplitude=w,gain=gain))
 return outv
def summary(r):
 for name in ['all','lite']:
  for mode in ['learn','select']:
   for n in (4,8,16,28):
    v=[q for q in r if q['tag']==name and q['depth']==n and q['i']in ids(mode)]
    if not v:continue
    print(name,mode,n,[(w,np.round([np.mean([a['gain']for a in v if a['kind']==t and a['amplitude']==w])for t in 'ASMG'],4).tolist())for w in (.625,1)],flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:v=sum(ex.map(run,it.product('ASMG',['all','lite'])),[])
 write('teacher',v);summary(v)
