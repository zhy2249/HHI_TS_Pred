from chain import *
def robust(u,version='all'):
 # Discrete conditional saddle: maximize the least expected projected improvement by readout.
 # Average per active normalization, do not pool the two observations as independent windows.
 m,n,a,b,side,first,I=group()
 moments=[u[:4,0].mean(0),u[4:,0].mean(0),u[4:,2].mean(0)]
 if version=='axis':C=(((m*2+a)*2+first)*2+I)
 elif version=='short':C=((((m*3+n)*2+a)*2+first)*2+I)
 elif version=='shared':C=((m*3+n)*2+a)*2+b
 else:C=np.arange(len(m))
 if version=='nocos':moments=moments[::2]
 ok=m>0
 vals=[]
 for st in moments:
  w,k,h,eye=[np.bincount(C,x*ok)for x in st]
  for x in [k,h]:vals.append(np.divide(x,w,out=np.zeros_like(x),where=w>0))
 x=np.stack(vals);s=np.sign(x[0])
 # integer q6 centers, conservative limit +/- 1/8 step
 v=np.maximum(0,np.min(x*s,axis=0))*s
 return H(np.clip(np.rint(64*v[C]),-8,8)*ok)
def centroid(name='free'):
 u=np.load(data/'training.npz')['moments'];m,n,a,b,side,first,I=group()
 t=np.load(data/'policies.npz')
 R=robust(u)
 A=t['mix_pair'];Z=A*(m>0)
 return dict(J=A,N=Z,Jscalar=t['mix_axis'],R=R,Rscalar=robust(u,'axis'),Rshort=robust(u,'short'),Rsmall=robust(u,'shared'),R2=robust(u,'nocos'),M=Z*((m+n)==2),U=Z*(m+n==1),old=t['old_pair'])
def fixed(i,table):
 t,ac=old(i);x,o,l,w,d,p,I,ty,n,u,e,j=load(i,1)
 m=abs(o);s=state(m,l,u,e,j)
 pr=np.where((j^2)<=l[u],np.arange(len(j))+(j^2)-j,np.arange(len(j)))
 tu=np.repeat(np.arange(len(t)),t[:,-1])
 loc=e[tu]-l[tu]+ac[:,0];peer=pr[loc]
 valid=(m[loc]<=2)&(m[peer]<=2)&(peer!=loc)
 key=((((((2*I[tu]+(j[loc]==l[tu]))*2+(j[loc]%4<2))*3+m[loc].clip(0,2))*3+m[peer].clip(0,2))*2+s[loc]%2)*2+s[peer]%2)
 a=table[key]*valid
 assert not np.any(table[group()[0]==0])
 delta=np.clip(ac[:,3]+np.sign(a)*np.floor(abs(a)*d[tu]/64+.5),1,32767)-ac[:,3]
 g=w[tu]*delta*(2*ac[:,4]-delta);k=w[tu]*delta*(2*ac[:,5]-delta)
 return dict(local0=pct(i,g.sum()),post=pct(i,k.sum()),n=len(m),nonzero=len(ac),touched=int((delta!=0).sum()),first=pct(i,g[p[tu]==0].sum()),unit=pct(i,g[m[loc]==1].sum()),coupled=pct(i,g[m[peer]>0].sum()),slots=int(valid.sum()))
def run0(i):
 tables=centroid();z=[]
 b=Batch(i);old0=get(b,'best')
 for name in ['J','N','Jscalar','R','Rscalar','Rshort','Rsmall','R2','old']:
  table=H(tables[name])
  q=wide(b,old0,table,4)
  x=compare(b,old0,q,table)
  g={'local0':0,'post':0}if i<6 or name=='J' else fixed(i,table)
  z.append(dict(i=i,name=name,project=x['gain'],reselect=x['reselect'],local0=g['local0'],post=g['post']))
 return z
if __name__=='__main__':
 f=centroid();np.savez(data/'banks.npz',**f)
 print([(k,np.count_nonzero(v))for k,v in f.items()])
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(run0,list(range(4))+ids('select')))
 write('robust',sum(r,[]))
 for y in zip(*r):
  print(y[0]['name'],np.round([np.mean([t[k]for t in q])for q in [y[:4],y[4:]]for k in ['project','reselect','local0','post']],5))
