"""Observation-level alternative matrices and a label-dependent prefix tree."""
from objective import *
def signals(z,b,method):
 # Eligible flag, trigger and charges depend on each trial word (including its tier)
 k=z[:,:,6];slot=z[:,:,9].astype(int);s=z[:,:,10].astype(int);h=z[:,:,11].astype(int);tier=z[:,:,12].astype(int)
 y=np.where(slot>3,slot-2,slot)
 c=(h^s) if b else ((h&1)*2+h//2)
 return k,slot,s,h,tier,y,c
def choice(z,b,rule):
 k,t,s,h,f,y,c=signals(z,b,rule)
 if rule in ['A','C']:return k*0
 active=f>=2
 n=16 if b else 7
 if rule=='exit': c=s
 if rule=='spread':c=h
 a=(k>=n)&active
 if rule.startswith('K'):a=active&(k>=int(rule[1:]))
 if rule=='weak':return np.where(a,shift(c^y,'soft'),0.)
 if rule=='M1':return np.where(a,shift(c^y,'one'),0.)
 if rule=='ideal':return np.where(a,f,0.)
 if rule=='skip':return np.where(a,2.,0.)
 if rule=='M3':
  extra=(f==3)&(k>=24)
  return np.where(a,shift(c^y,'full')+np.where(extra,np.where((s&1)==(t>=4),1.,-big),0.),0.)
 if rule=='M3L':
  extra=(f==3)&(k>=24)
  return np.where(a,shift(c^y,'full')+np.where(extra,np.where((z[:,:,8].astype(int)&1)==(t>=4),1.,-big),0.),0.)
 if rule=='hybrid':
  return np.where(a,shift(c^y,'full'),np.where((k>=7)&active,shift(c^y,'one'),0.))
 if rule=='tr':
  return np.where(active & (k>=n),shift(c^y,'full'),np.where(active&(k>=7),shift(c^y,'triple'),0.))
 if rule=='wide':return np.where(a,shift(c^y,'full'),np.where(active&(k>=7),shift(c^y,'soft'),0.))
 if rule=='strict':return np.where(active & (k>=16),shift(c^y,'full'),0.)
 return np.where(a,shift(c^y,'full'),0.)
def trim(z,p,b,mode):
 if mode=='old':return z
 if mode=='rp':return p
 k,t,s,h,f,y,c=signals(p,b,'')
 live=(k>=(16 if b else 7))&(f>=2)
 if mode=='active':mask=live
 if mode=='quiet':mask=~live
 if mode=='couple':mask=((s^h)&1)==0
 if mode=='reserve':mask=(c==y)&live
 if mode=='spare':mask=~((c==y)&live)
 if mode=='dense':mask=k>=16
 if mode=='low':mask=k<16
 # Rule must be applied to the individual path producing its label, not comparing labels of different bases
 ko,ti,so,ho,fo,yo,co=signals(z,b,'')
 live0=(ko>=(16 if b else 7))&(fo>=2)
 mm={'active':live0,'quiet':~live0,'reserve':(co==yo)&live0,'spare':~((co==yo)&live0),'dense':ko>=16,'low':ko<16,'couple':((so^ho)&1)==0}[mode]
 # Both occupied and displaced addresses can generate different K classes, keep both outcomes
 special=p[:,:,13]>0
 old=z.copy();old[:,:,0]+=np.where(mm&special,big,0)
 add=p[:,np.where(special[0])[0],:].copy()
 add[:,:,0]+=np.where(mask[:,np.where(special[0])[0]],0,big)
 return np.concatenate([old,add],axis=1)
def best(z,b,channel,side='raw'):
 c=choice(z,b,channel);v=alternative(z,None,side)
 price=1. if side not in ('low','high') else .85 if side=='low' else 1.15
 a=(v-price*c).argmin(1);u=np.arange(len(a));gain=c[u,a]
 y=z[u,a].astype('f8');y[:,0]-=gain;y[:,5]-=gain
 assert np.max(y[:,0])<big/2
 return np.c_[y,gain]
def delta(a,b):
 # b relative to a
 d=a[:,0]-b[:,0];t=b[:,14]-a[:,14]
 dR=a[:,5]-b[:,5]
 same=np.all(a[:,[9,13]]==b[:,[9,13]],axis=1)
 letter=np.any(a[:,[6,7,8,10,11]]!=b[:,[6,7,8,10,11]],axis=1)
 return np.c_[d,d+a[:,1]-b[:,1],d+a[:,2]-b[:,2],d+a[:,3]-b[:,3],d+a[:,4]-b[:,4],t,t-d,dR,d-dR,d.clip(min=0),(-d).clip(min=0),~same|letter,~same,same&letter,b[:,14]>0,b[:,13]==1]
cases=[('plain','old','A'),('rp','rp','C'),('fold','old','M2'),('both','rp','M2'),('three','rp','M3'),('last','rp','M3L'),('one','rp','M1'),('soft','rp','weak'),('plain3','old','M3'),('plain3L','old','M3L'),('strict','rp','strict'),('gate','active','M2'),('gate0','active','A'),('other','quiet','M2'),('tied','couple','M2'),('keep','spare','M2'),('paired','reserve','M2'),('strong','dense','M2'),('weak','low','M2'),('hyb','rp','hybrid'),('tr','rp','tr'),('wide','rp','wide'),('bound','old','ideal'),('plainS','old','exit')]
def dev(i):
 ans=[]
 for b in [0,1]:
  a,z,p=aligned(i,b)
  ref=best(z,b,'A')
  for tag,geo,m in cases:
   l=trim(z,p,b,geo);r=best(l,b,m)
   stat=sum0(i,tag,a[:,0],delta(ref,r))
   ans.append(dict(i=i,b=b,tag=tag,geo=geo,rule=m,**stat))
 return ans
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:r=sum(ex.map(dev,ids('learn')+ids('select')),[])
 write('coupled',r)
 y=average(r,'coupled_mean',['b','tag','geo','rule'],list(r[0])[5:])
 for tag,_,__ in cases:
  def stats(g):
   return np.round(np.sum([[v[k]for k in ['raw','local','post','alt','Is','Is_f']]for v in y if v['split']==g and v['tag']==tag],0),4)
  print(tag,stats('learn'),stats('select'))
