from joint import estimate,metric,groups,source,write,loadL,data,cache,np,ProcessPoolExecutor,lut
from init import *
def loadP(i):
 with np.load(data/f'P{i}.npz')as f:return {k:f[k].astype('i4')for k in f.files}
def inspect(i):
 v=loadL(i);q=loadP(i);u=v['edge']==2;ix=np.where(u)[0];l=len(ix)
 assert l==len(q['gx']) and np.array_equal(q['fr'],v['fr'][u])
 grp=lambda x:np.searchsorted([0,1,2,3,5,7,11,15,23,31,47,63,95,127],x.astype(int)-1)
 assert np.array_equal(grp(v['x'][u]),q['gx'])and np.array_equal(grp(v['y'][u]),q['gy'])and np.all(q['reverse']==0)
 a=q['which'];x=q['axis']==1;y=~x
 assert np.all(q['axis']>=1)and np.all(q['axis']<=2)
 head=np.cumsum(q['count'])-q['count']
 nx=q['gx']+(q['gx']<q['maxX']);ny=q['gy']+(q['gy']<q['maxY'])
 assert np.array_equal(nx+ny,q['count'])
 assert np.array_equal(q['t'],np.arange(len(a))-head[a]-y*nx[a])
 assert np.all((q['r']<512)&(q['cost']==lut[q['r'],q['truth']]))
 return dict(i=i,tu=l,pos=len(v['m']),body=int(v['n'].sum()),prefix=len(a),sig=sumc(v['sig']),gt1=sumc(v['g1']),higher=sumc(v['tail']),last=sumc(q['cost']),paired=int(np.minimum(nx,ny).sum()),slots1=int(sum(nx==0)),slots2=int(sum(ny==0)),inferred=sum(v['edge']>0),sumLevel=int(v['m'].sum()))
def tables(i,mode='joint'):
 q=loadP(i);a=q['which'];y=q['axis']-1;x=1-y;t=q['t']
 z=q['node'];m=q['mode'];p=q['prediction']
 cur=q['maxX'][a]*x+q['maxY'][a]*y;other=q['maxY'][a]*x+q['maxX'][a]*y
 g=q['gx'][a]*y+q['gy'][a]*x
 # Order of observations. Pair when both prefix axes are still alive, X first conceptually.
 if mode=='joint':
  exposed=np.minimum(g,t+y)
 elif mode=='old':exposed=g*y
 elif mode=='blind':exposed=0*g
 elif mode=='single':exposed=(g>0)*y
 else: raise ValueError(mode)
 hist=t+y-exposed
 R=q['r']
 T=t.clip(0,5);sep=np.minimum(hist,4)
 leader=((t+y)==0)
 h=np.minimum(5,cur//2);small=np.minimum(5,other//2)
 Q=(z[:,0]-64)[a];b=q['inter'][a]+(m[a]!=1)*2
 pred=np.where(p==1,0,np.where(p==2,1,np.where(p<=5,2,np.where(p==6,3,np.where(p==9,4,5)))))[a]
 ctx=((q['c']>=1125)*1)
 base=np.where(y==0,711,750)+ctx*414
 loc=q['c']-base
 assert loc.min()>=0 and loc.max()<39
 w=z[:,38:54].astype(int)
 d=dict(T=T,t=t.clip(0,9),x=y,p=pred,b=b,g=ctx,h=h,k=small,a=np.clip(cur-t,1,5)-1,e=exposed.clip(0,6),v=T+6*y,
  H=sep,s=np.minimum(3,hist),u=np.where(leader,0,np.where(hist==0,1,np.where(exposed==0,2,np.where(hist==1,3,4)))),G=np.minimum(2,hist),
  Q=np.searchsorted([23,28,33,38],Q),l=np.searchsorted([0,2,5,9],(other-exposed).clip(0)),B=(cur>other).astype(int)+2*(cur<other),
  C=loc,P=np.searchsorted([7,15,31,63,95,127,191,255,319,383,415,447,479,495,503],R),
  w=np.minimum(cur+other,20)//2,r=np.minimum(4,(w[:,0]+w[:,1])//4)[a],f=np.minimum(4,(w[:,2]+w[:,3])//4)[a],
  n=np.minimum(4,np.maximum(w[:,12],w[:,13])//2)[a],j=(q['qtdepth'][a]).clip(0,4),A=np.where(t>=1,1,0),z=(q['mask'][a]//2)%4)
 return d,q['truth'].astype(float),R
dims={'T':6,'t':10,'x':2,'p':6,'b':4,'g':2,'h':6,'k':6,'a':5,'e':7,'v':12,'H':5,'s':4,'u':5,'G':3,'Q':5,'l':5,'B':3,'C':39,'P':16,'w':11,'r':5,'f':5,'n':5,'j':5,'A':2,'z':4}
def addr(d,k):
 x=d[k[0]]
 for a in k[1:]:x=x*dims[a]+d[a]
 assert min(x)>=0 and max(x)<np.prod([dims[a]for a in k])
 return x
def features(ix,keys,mode):
 v=[tables(i,mode)for i in ix]
 a=[np.concatenate([addr(d,k)for d,y,r in v])for k in keys]
 return a,np.hstack([y for d,y,r in v]),np.hstack([r for d,y,r in v]),[len(y)for d,y,r in v]
small=['x','T','b','h','B','g','P','Q','k','p','u','G','e','w','j','a','z']
pair=['vG','xu','eu','eB','eb','ex','Tg','kH','vB','bG','up','hb','bp','xP','xk','hT','TA','gb','Tp','xp','pg','Qb','TP','uP','bP','gP','hP','jT','Ae','Thk','THB','uh','ke','hB','Ce','CG']
def learn(opt):
 import joint
 joint.dims=dims
 mode,kind=opt
 keys=small+(pair if kind>0 else [])+(['f','r','n','fr','nr','nb','Tb','vr','vf','np'] if kind==2 else[])
 if mode in ('old','single','blind'):
  keys=[k for k in keys if all(t not in k for t in 'HuGle')]
  keys+=['e','xe','eb','eB','ve','Ce','ke','he','ep','exP']if kind else['e']
 t=[]
 for name in ['fit','dev']:
  ii=groups()[name];x,y,r,n=features(ii,keys,mode)
  if name=='fit':
   weights,s=estimate(keys,x,y,r,l2=5,cycles=5)
  else:
   s=np.log((r+.5)/(511.5-r))
   for a,v in zip(x,weights):s+=v[a]
  val=np.split(metric(s,r,y),np.cumsum(n)[:-1])
  for i,g in zip(ii,val):
   t.append(dict(i=i,mode=mode,family=kind,price=round(g.sum()*100/int(source()[i]['bits']),7)))
  print(mode,kind,name,round(np.mean([w['price']for w in t[-len(ii):]]),6),sum(map(len,weights)),flush=True)
 return t
if __name__=='__main__':
 with ProcessPoolExecutor(4)as f:write('coverage',list(f.map(inspect,range(40))))
 with ProcessPoolExecutor(4)as f:write('axes',sum(f.map(learn,[('joint',0),('joint',1),('old',1),('blind',1),('joint',2),('single',1)]),[]))
