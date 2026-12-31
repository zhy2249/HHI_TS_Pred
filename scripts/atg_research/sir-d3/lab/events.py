from base import *
import numpy as np
import struct
d2=p/'sir-d2'
core=[7,19,6,3,5,4]
width=[30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18]
odds=np.loadtxt(meta/'ratio.dat',int)
xx=2*np.arange(512)[None,:]+1
x0=xx*odds[:,0,None];y0=(1024-xx)*odds[:,1,None]
pr=(512*x0//(x0+y0)+.5)/512
step=math.log(2.)/64
def prob(raw,d):return pr[np.clip((d+194)//4,0,96),raw]
def loss(p,y):return -np.log2(np.where(y,p,1-p))
tags=by(get('tags'),lambda r:int(r['group']))
words={(int(q['group']),int(q['slot']),int(q['bit'])):q['term'] for q in get('atoms')}
acodes={(int(q['group']),int(q['slot']),int(q['bit'])):int(q['atom']) for q in get('atoms')}
def inputs(g,mask):
 a={}
 for j in range(width[g]):
  if mask>>j&1:
   for k in range(6):a.setdefault(acodes[g,j,k],6*j+k)
 return sorted(a.values())
def term(g,i):return words[g,i//6,i%6]
def simple(g,i):
 s=term(g,i)
 s=s.replace('g6:','').replace('g14:','').replace('clip(','(').replace('int(','(').replace('(raw)','raw')
 s=s.replace('(','').replace(')','')
 def alias(m):
  v=int(m[1]);return ('t['+str(v-176)+']') if 176<=v<=319 and g in core else ('q'+str(v))
 return re.sub(r'q(\d+)',alias,s)
def concept(g,i):
 s=simple(g,i).split('<=')[0]
 if s.startswith('t['):
  k=int(s.split(']')[0][2:])
  if k in (12,27,28,29,31):return 'ref'
  if 44<=k<=61:return 'structure'
  if 62<=k<=75:return 'motion'
  if k>=76:return 'warp'
  return 'texture'
 if 'history'in s or 'p.last'in s:return 'history'
 if 'm.'in s or 'raw' in s:return 'prob'
 if s.startswith('q') and s[1:].isnumeric():
  n=int(s[1:])
  if n==0:return 'ctx'
  if n==1 or 96<=n<=119:return 'prob'
  if 16<=n<=39:return 'history'
  if n>=48:return 'neighbor'
 if s.startswith('c==')or s=='c':return 'ctx'
 if 'evidence' in s:return 'neighbor'
 return 'geometry'
def roster(g):
 return [(i,int(q['task']),int(q['mask'])) for i,q in enumerate(tags[g])]
class Events:
 def __init__(self,g,part='fit',cap=170000,seed=312190):
  source0='v' if part=='check'else'b'
  self.g=g;w=width[g]+4;data=np.memmap(work/f'{source0}{g}.data',mode='r',dtype='u1').reshape(-1,w)
  cuts=[r.split()for r in (meta/f'{source0}.txt').read_text().splitlines()if int(r.split()[0])==g]
  assert sum(int(k[2])for k in cuts)==len(data)
  first=0;vs=[];weights=[];num=[];ra=[];r0=np.random.default_rng(seed+g)
  use=lambda r:part=='check' or int(r[3])==int(part=='fit')
  total=sum(int(r[2])for r in cuts if use(r))
  for h in cuts:
   n=int(h[2]);a=data[first:first+n];first+=n
   if not use(h):continue
   count=max(1,round(n/total*cap))if 0<cap<total else n
   sel=a if count==n else a[np.sort(r0.choice(n,count,replace=False))]
   y=np.array(h[5:9],float)
   tasks=sel[:,1]>>2
   s=y[tasks]*(n/count)
   if part=='fit':s*=np.clip(math.sqrt(120000./s.sum()),.35,2.7)
   vs.append(sel);weights.append(s);num.append(np.full(count,int(h[1]),dtype='i2'));ra.append(np.full(count,int(h[4]),dtype='i1'))
  ar=np.concatenate(vs);self.cfg=np.concatenate(ra);self.ids=np.concatenate(num);self.w=np.concatenate(weights)
  if part=='fit':
   for c in (0,1):
    i=self.cfg==c;self.w[i]*=.5*len(self.w)/self.w[i].sum()
  self.raw=(ar[:,0].astype(int)+(ar[:,1].astype(int)<<8))&511;self.y=ar[:,1]>>1&1;self.task=ar[:,1]>>2
  self.d=ar[:,2].astype('i2')+(ar[:,3].astype('i2')<<8);self.a=ar[:,4:]
  self.mask=((self.a!=255)@(1<<np.arange(width[g],dtype='i4')))
  self.p=prob(self.raw,self.d.astype(int));self.curve=self.w*self.p*(1-self.p)
  self.b=loss((self.raw+.5)/512,self.y);self.ref=loss(self.p,self.y)
  self.mode=np.full(len(self.w),-1,int)
  for i,r,mask in roster(g):self.mode[(self.task==r)&(self.mask==mask)]=i
  assert np.all(self.mode>=0)
 def select(self,i,cols=None,idx0=None):
  if idx0 is None:idx0=np.flatnonzero(self.mode==i)
  ff=np.array(inputs(self.g,roster(self.g)[i][2])if cols is None else cols,dtype=int)
  y=np.empty((len(ff),len(idx0)),np.uint8)
  for m,k in enumerate(ff):
   v=self.a[idx0,k//6];assert np.all(v<64);y[m]=v>>(k%6)&1
  return y.T
 def soft(self,mix=0):
  if not mix:return self.d.astype(float)
  return self.d+mix*np.clip((self.y-self.p)/(self.p*(1-self.p)*step),-360,360)
def probe():
 out=[]
 for g in core:
  a=Events(g,cap=140000)
  for i,r,mask in roster(g):
   xx=a.mode==i;cols=inputs(g,mask);z=a.select(i);v=a.curve[xx];d=a.d[xx]
   q=v@z/v.sum();cov=(v*d)@z/v.sum()-q*(v@d/v.sum())
   k=np.argsort(-cov**2/(q*(1-q)+.0001))[:8]
   print(g,i,len(d),len(cols),np.round(v@d/v.sum(),1),round(np.std(d),1),[simple(g,cols[h])for h in k[:4]],flush=True)
   for j,m in enumerate(cols):
    out.append(dict(group=g,mode=i,task=r,pattern=mask,position=m,formula=simple(g,m),domain=concept(g,m),active=q[j],contrast=cov[j]/max(.0001,q[j]*(1-q[j]))))
 save('raw_columns',out)
if __name__=='__main__':probe()
