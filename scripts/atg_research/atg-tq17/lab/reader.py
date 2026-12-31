from partition import *
@lru_cache(None)
def book(b,kind):
 if kind=='plain':return simpler(b)
 if kind=='id':return np.tile(np.arange(4),(4,1))
 if kind=='phase':return np.repeat(np.arange(4),4).reshape(4,4)
 t=next(t for t in read(out/'placements.csv') if int(t['b'])==b and t['geo']==('old'if kind=='old'else 'active' if kind=='active' else 'rp'))
 return address(t['shared' if kind=='shared' else 'table'])
def award(z,b,typ,kind):
 k,t,s,h,f,y,c=signals(z,b,typ)
 if typ=='A':return k*0
 low=7 if not b else 16
 pre=book(b,kind)[s,h]
 if typ=='I':return np.where((f>=2)&(k>=low),2.,0.)
 if typ=='F':return np.where((f>=2)&(k>=low),f,0.)
 ret=shift(y^pre,{'1':'one','2':'full','E':'soft','T':'triple'}[typ])
 return np.where((f>=2)&(k>=low),ret,0.)
def pick0(v,r,objective='raw'):
 p=alternative(v,None,objective);f=.85 if objective=='low'else 1.15 if objective=='high'else 1.
 j=(p-f*r).argmin(1);a=np.arange(len(j));x=v[a,j].astype(float);g=r[a,j]
 x[:,0]-=g;x[:,5]-=g;assert np.all(x[:,0]<big*.5)
 return np.c_[x,g]
# Channel profiles: A,C old and replacement explicitly signaled; D uses conditional replacement only when actually carrying information
profiles={
 'A':('old','A','plain'),'C':('rp','A','plain'),'Cg':('active','A','plain'),
 'B':('old','2','active'),'D':('active','2','active'),'J':('rp','2','rp'),
 'B0':('old','2','plain'),'D0':('active','2','plain'),'J0':('rp','2','plain'),
 'B1':('old','1','active'),'D1':('active','1','active'),'T':('active','T','active'),'E':('active','E','active'),
 'Bh':('old','2','id'),'Bs':('old','2','phase'),'G':('active','2','shared'),
 'F':('active','I','active'),'F0':('old','I','plain'),'BF':('old','F','active')}
def trial(i):
 z=[]
 for b in [0,1]:
  a,x,u=aligned(i,b);r={'old':x,'rp':u,'active':trim(x,u,b,'active')}
  w={name:pick0(r[op],award(r[op],b,typ,kind))for name,(op,typ,kind)in profiles.items()}
  for j in w:
   v=delta(w['A'],w[j])
   s=sum0(i,j,a[:,0],v);z.append(dict(i=i,b=b,rule=j,**s))
 return z
def summary0(res):
 z=[]
 for i in sorted(set(t['i']for t in res)):
  for j in profiles:
   a,b=[t for t in res if t['i']==i and t['rule']==j]
   z.append(dict(i=i,case=rows[i]['case'],rule=j,**{k:a[k]+b[k]for k in list(a)[3:]}))
 return z
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:x=sum(ex.map(trial,ids('learn')+ids('select')),[])
 write('design_points',x);z=summary0(x)
 r=average(z,'design_mean',['rule'],list(z[0])[3:])
 for j in profiles:
  v=[t for t in r if t['rule']==j]
  print(j,' / '.join(' '.join('%.4f'%t[k]for k in ['raw','local','post','alt','Is'])for t in v))
