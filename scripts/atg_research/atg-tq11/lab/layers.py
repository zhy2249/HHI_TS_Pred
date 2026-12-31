import itertools as it
from axes import loadP,tables
from marks import columns,cache
from init import *
def scene(q):
 a=q['node'].astype(int)
 S=a[:,2]+a[:,3]
 l=a[:,10]+a[:,11];u=a[:,12]+a[:,13]
 m=q['maxX']+q['maxY'];x=q['maxX'];y=q['maxY']
 b=a[:,38]+a[:,39];f=a[:,40]+a[:,41];a0=a[:,0]
 corr=lambda x:np.clip(x+15,0,31)
 return dict(qp=a0-64,area=S,sx=x,sy=y,QD=a[:,5],w=a[:,2],h=a[:,3],aspect=corr(x-y),stretch=corr(a[:,2]-a[:,3]),QT=q['qtdepth'],PA=q['prediction'],PT=q['mode'],merge=(q['prediction']==9),co=q['mask']//2,uv=(q['mask']&6)>0,slice=q['inter'],B=b,fill=f,near=max0(a[:,38],a[:,39]),sil=(a[:,36]==1)*1+(a[:,37]==1),dm=(a[:,36]%2==0)*1+(a[:,37]%2==0),shape=corr(2*S-l-u),rel=corr(b-S),coverage=corr(2*b-m),power=a[:,46]+a[:,47],nearwidth=a[:,48]+a[:,49],high=a[:,50]+a[:,51],live=corr(2*b-l-u),type0=a[:,18],type1=a[:,19])
def max0(a,b):return np.maximum(a,b)
def pressure(U,R):
 return dict(disagree=U[:,0],fast=U[:,1],slow=U[:,2],wgt=U[:,5],fstep=U[:,3],sstep=U[:,4],prior=R//8,polar=abs(R.astype(int)-256)//4,gap=np.clip(U[:,1].astype(int)-U[:,2]+24,0,48))
def mk(i,typ,order='joint',rich=1):
 q=loadP(i);z=np.load(data/f'E{i}.npz');s=scene(q)
 if not rich:s={k:v for k,v in s.items() if k not in ['B','fill','near','sil','dm','shape','rel','coverage','power','nearwidth','high','live','type0','type1']}
 if typ=='A':
  f,y,r=tables(i,order);u=q['which'];mx=q['maxX'];my=q['maxY'];node=q['node']
  f.update({k:v[u]for k,v in s.items()});f.update(pressure(z['axes'],r))
  # min axis knowledge as a synchronous support event
  a=q['axis'];X=(a==1);t=q['t'];v=(~X)*q['gx'][u]+X*q['gy'][u]
  seen=np.minimum(v,t+(~X))if order=='joint'else (v*(~X) if order=='old'else 0*v)
  f['stage']=t;f['alive']=np.where(X,t>0,True)*(v>=t+(~X)) if order=='joint' else seen.clip(0,1)
  f['other']=seen;f['remain']=np.where(X,mx[u],my[u])-t;f['price']=np.minimum(r,511-r)//4
  f['vol']=np.clip(t*2+seen*2-mx[u]-my[u]+25,0,63)
  if rich:
   f['front']=np.minimum(31,np.maximum(0,14+t*2+2*seen-s['B'][u]))
   f['slab']=np.minimum(63,np.maximum(0,32+s['fill'][u]-2*(t+seen)))
 elif typ in ['S','M','G']:
  v=loadL(i);m=v['m'].astype(int);edge=v['edge'].astype(int);cnt=v['n'].astype(int);idx=np.cumsum(cnt)-cnt
  new=np.cumsum(edge==2)-1
  if typ=='G':
   k=np.repeat(np.arange(len(m)),cnt);level=np.arange(k.size)-idx[k]+(edge[k]>0)
   which=np.where(level>=2)[0];start=k[which];ks=level[which]
   f=dict(stage=ks,stage1=ks.clip(0,4),energy=np.minimum(28,ks*4-v['mass'][start]+14).clip(0),diff=np.clip(ks*2-v['mass'][start]+v['occupied'][start]+15,0,31))
   f['g1']=z['pr'][idx[start]+(edge[start]==0)]//8
  else:
   b=0 if typ=='S' else 1
   start=np.where((edge==0) if not b else (m>0))[0];which=idx[start]+b*(edge[start]==0)
   h=columns(i,b)
   f={k:a for k,a in h.items()if k not in ('target','inp','fr')}
  y=z['truth'][which];r=z['pr'][which];U=z['state'][which]
  t=new[start]
  f.update({k:v[t]for k,v in s.items()});f.update(pressure(U,r))
  mass=v['mass'][start].astype(int);num=v['occupied'][start].astype(int);depth=v['position'][start].astype(int);L=v['span'][start].astype(int)
  x=v['x'][start].astype(int);y0=v['y'][start].astype(int)
  g=np.flatnonzero(edge==2);clk=start-g[t]
  f.update(state=v['state'][start],low=v['state'][start]%2,dc=depth==1,x0=x,y0=y0,xy=x+y0,
           first=v['edge'][start],local=mass,weight=mass-num,nz=v['nz'][start],step=v['step'][start],
           occup=num,addr=(z['cls'][which]%44),tilt=np.clip(mass-2*num+8,0,31),
           tilt2=(mass*4//(1+num)),sumpos=depth,span=L,over=L-depth,
           globalX=np.maximum(0,x+q['maxX'][t]-1),relative=np.minimum(31,depth*16//L),
           envelope=(q['gx'][t]+q['gy'][t]),lx=q['gx'][t],ly=q['gy'][t],
           axisratio=np.clip(q['gx'][t]-q['gy'][t]+15,0,31),
           outerX=(x==v['x'][g[t]]),outerY=(y0==v['y'][g[t]]),
           relX=np.clip(v['x'][g[t]]-x+12,0,31),relY=np.clip(v['y'][g[t]]-y0+12,0,31))
  if typ!='S':f['sigP']=np.where(edge[start]==0,v['pr'][start]//8,63)
  f['headCost']=q['r'][np.cumsum(q['count'])[t]-q['count'][t]]//8
  f['lastGT']=np.where(clk>0,z['pr'][idx[g[t]]]//8,0)
  f['previous']=np.where(clk>0,m[start-1],0)
  f['previous2']=np.where(clk>1,m[start-2],0)
 else:raise ValueError(typ)
 f={k:np.clip(f[k],0,63).astype('u1')for k in sorted(f)}
 return f,y.astype('u1'),r.astype('u2')
def sample(t):
 i,typ=t;f,y,r=mk(i,typ)
 a=np.stack([v for v in f.values()])
 np.savez(cache/f'bank{typ}{i}.npz',X=a,R=r,Y=y,names=np.array(list(f)))
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(4)as ex:list(ex.map(sample,it.product(ids('learn','select'),'ASMG')))
