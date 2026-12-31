from stats16 import *
from time import monotonic
# Each masked subset of six conditions contributes 2^k buckets. Concatenation covers 3^6 = 729 cells.
t=np.arange(64);masks=(t[None,:]&t[:,None]);address=np.empty_like(masks)
A=[];block=[];starts=[];ends=[];widths=[]
for h in range(64):
 starts.append(len(A));v,i=np.unique(masks[h],return_inverse=True);widths.append(int(h).bit_count());address[h]=i+len(A)
 A.extend((masks[h][None,:]==v[:,None]).astype(float));block.extend([h]*len(v));ends.append(len(A))
A=np.array(A);starts=np.array(starts);block=np.array(block);widths=np.array(widths)
assert len(A)==729
def attr(cases,h,g):
 sm=np.maximum(A@h,1.e-11);coef=A@g
 x=np.clip(np.rint(coef/sm),-127,127)
 def score(y):return np.add.reduceat(y*(.5*sm*y-coef),starts)
 loss=score(x);vectors=[x];scores=[loss]
 for step,lo in cases:
  y=lo+step*np.clip(np.rint((coef/sm-lo)/step),0,15)
  scores.append(score(y));vectors.append(y)
 return np.array(scores),vectors
class Target:
 def __init__(self,g,part):
  self.g=g;self.n,self.c,self.f,self.v,self.d,self.b,self.H=get(part,g)
  self.N=width[g];self.R=D[index[g]:index[g+1],7:].astype(float)
  self.h=self.H.diagonal().reshape(-1,64).copy()
  self.cases=[]
  for row in self.R:
   sub=[(s,-8*s)for s in (1,2,4,8,16)]
   if np.min(row)>=0:sub.extend((s,0)for s in (1,2,4,8))
   self.cases.append(sub)
  self.avg=self.c.astype(float).sum(axis=1)/2218850
 def fit(self,tag,penalty,price,grad,reg,r0,rounds=5,full=True,keep=False):
  w=self.R.copy();margin=self.h*reg+r0
  R=self.H.copy()
  if not full:R=np.diag(np.diag(R))
  j=np.arange(len(R));R[j,j]+=margin.ravel()
  ray=grad*self.d.copy();diag=self.h+margin
  pattern=[None]*self.N
  for n in range(rounds):
   for i in (reversed(range(self.N))if n%2==0 else range(self.N)):
    idx=slice(64*i,64*i+64);h=diag[i]
    cost,opts=attr(self.cases[i],h,ray[idx]+h*w[i])
    runtime=self.avg[i]*((widths>0)*2+widths+1.5*(widths>1))
    memory=(1<<widths)*.5+3.0*widths+1
    rate=np.broadcast_to(memory,cost.shape).copy();rate[0]+=(1<<widths)*.5
    cost+=penalty*rate+price*runtime
    if keep:cost[:,:63]=np.inf
    j=int(cost.argmin());shape=j&63;kind=j>>6
    new=opts[kind][address[shape]]
    pattern[i]=dict(key=tag,g=self.g,j=i,row=index[self.g]+i,mask=shape,conditions=widths[shape],bits=8 if not kind else 4,step=1 if not kind else self.cases[i][kind-1][0],zero=0 if not kind else self.cases[i][kind-1][1],active=int(self.c[i].sum()))
    if np.any(new!=w[i]):
     # R is symmetric. This orientation keeps a 64-row block contiguous.
     ray-=(new-w[i])@R[idx]
     w[i]=new
  return w,pattern
 def evaluate(self,x):
  dz=(x-self.R).ravel()
  return np.array([dz@self.d,.5*dz@(self.H@dz),dz@self.b])
def train(grid,series):
 sec=monotonic();layouts=[];costs={v:np.zeros(3)for v in grid};values={v:[]for v in grid}
 for g,n in enumerate(width):
  if not n:continue
  t0=Target(g,'train');v0=Target(g,'select')
  for name,args in grid.items():
   v,a=t0.fit(name,*args);costs[name]+=v0.evaluate(v)
   layouts+=a;values[name].append(v)
  print(g,round(monotonic()-sec,1),flush=True)
 save16(series+'_layout',layouts)
 f=100.*unit**2/math.log(2)/sum(int(z['bits'])for z in co.values()if z['part']=='select')
 rows=[]
 for name,args in grid.items():
  w=np.concatenate(values[name]);assert np.all(w.astype('i1')==w)
  writearr(name,w.astype('i1').tobytes())
  a=[u for u in layouts if u['key']==name];assert len(a)==354
  deg=np.array([r['conditions']for r in a]);calls=np.array([r['active']for r in a])
  weights=sum((1<<int(u['conditions']))*u['bits']for u in a)/8
  l,h,b=costs[name]*f
  r=dict(key=name,amount=weights,terms=deg.sum(),live=(deg>0).sum(),single=(deg==1).sum(),bytes8=sum(v['bits']==8 for v in a),reads=float((calls*(deg>0)).sum()/calls.sum()),tests=float((calls*deg).sum()/(calls.sum()*6)),gain=l-h,raw=b-h)
  print(name,*[round(float(x),5)for x in list(r.values())[1:]]);rows.append(r)
 save16(series+'_model',rows)
grid={'F0':(0.,0.,.5,.15,256,4,True,True),'F1':(0.,0.,0.,0.,1,1,True,True),
 'F2':(1000,0,.5,.12,128),'F3':(3000,0,.5,.12,128),'F4':(10000,0,.5,.12,128),
 'F5':(3000,16000,.5,.12,128),'F6':(3000,60000,.5,.12,128),'F7':(3000,16000,0.,.05,8),
 'F8':(3000,16000,.5,.12,128,1,False),'F9':(3000,16000,.7,.3,512)}
if __name__=='__main__':train(grid,'path')
