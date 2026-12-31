from validate import *
def trace(h,p,field=0,kind=0,rho=1.):
 # Independent batch min-sum path, including a distinct traceback for each terminal.
 n=len(h);ii=np.arange(n);init=h[:,3].astype(int);l=h[:,2].astype(int);w=h[:,0];D=h[:,1]
 x=p[:,:,field];V=np.full((n,4),1.e60);V[ii,init]=0;fees=np.zeros_like(V)
 ptr=np.zeros((16,n,4),'i4');qv=ptr.copy()
 for j in range(15,-1,-1):
  act=l>=j;mag=np.abs(x[:,j]);old=np.abs(p[:,j,4]);prefix=np.floor(mag/(2*D)).astype(int)
  m=np.column_stack([np.broadcast_to(np.arange(4),(n,4)),(prefix[:,None]+np.arange(-3,5)).clip(4),old]).astype(int)
  cost=np.empty((4,2,n));im=np.zeros((4,2,n),'i4');fm=np.zeros_like(cost)
  key=p[:,j,3].astype(int)
  for a in [0,1]:
   z=np.where(m>0,2*m-a,0);d=np.floor(z*D[:,None]+.5);e=np.floor((z+1)*D[:,None]+.5)
   y=np.floor(d+(np.where(z>0,63//np.maximum(1,z),0))*(e-d)/1024).clip(0,32767)
   dist=w[:,None]*y*(y-2*mag[:,None])
   for s in (a,a+2):
    R=rho*(rate[s,key[:,None],np.minimum(m,15)]+2*np.log2(m.clip(15)/15.))
    val=V[:,s,None]+dist+R
    for b in [0,1]:
     g=np.where((m%2==b)&((m!=0)|(l[:,None]!=j)),val,1.e60)
     k=np.argmin(g,axis=1)
     cost[s,b]=g[ii,k];im[s,b]=m[ii,k];fm[s,b]=fees[:,s]+R[ii,k]
  oldV=V.copy()
  for t in range(4):
   s=t//2+2*(t%2);r=s^2;wins=cost[s,0]<=cost[r,1]
   V[:,t]=np.where(act,np.minimum(cost[s,0],cost[r,1]),oldV[:,t])
   fees[:,t]=np.where(act,np.where(wins,fm[s,0],fm[r,1]),fees[:,t])
   ptr[j,:,t]=np.where(act,np.where(wins,s,r),t)
   qv[j,:,t]=np.where(act,np.where(wins,im[s,0],im[r,1]),0)
 def recover(t):
  out=np.zeros((n,16));word=np.zeros((n,16),'i4')
  for j in range(16):
   m=qv[j,ii,t];s=ptr[j,ii,t]
   a=np.where(m==0,0,2*m-s%2);d=np.floor(a*D+.5);e=np.floor((a+1)*D+.5)
   sg=np.where(x[:,j]>=0,1,-1);out[:,j]=sg*np.floor(d+(np.where(a>0,63//np.maximum(a,1),0))*(e-d)/1024).clip(0,32767)
   word[:,j]=sg*m;t=s
  assert np.array_equal(t,init)
  return out,word
 return V,fees,recover
def study(i,nm='X2'):
 h,p,o=sheet(i);b=int(points()[i-6]['whole_bits']);n=len(h)
 plan=next(q for q in js(out/'exits.json')if q['name']==PICKS[nm])
 v,y,zz,off,s,rot=calc(h,p,plan);ii=np.arange(n);j=rot[:,1];k=rot[:,2];t=k/64.
 c=(1.-t*t)/(1+t*t);sn=2*t/(1+t*t)
 assert np.all(rot[:,0]==0)
 Z0,R0,restore=trace(h,p);a0=Z0.argmin(1);orig,qold=restore(a0)
 assert np.allclose(v.clip(max=1.e50),Z0.clip(max=1.e50),atol=1.e-6)
 pp=p.copy();pp[:,0,0]=c*p[:,0,0]+sn*p[ii,j,0];pp[ii,j,0]=-sn*p[:,0,0]+c*p[ii,j,0]
 Z1,R1,rotated=trace(h,pp);assert np.allclose(zz.clip(max=1.e50),Z1.clip(max=1.e50),atol=1.e-6)
 use=y[ii,s]<off.min(1);choice=np.where(use,s,off.argmin(1))
 Y,Q=rotated(np.where(use,s,zz.argmin(1)))
 rest,qq=restore(choice)
 Z=Y.copy();Z[:,0]=c*Y[:,0]-sn*Y[ii,j];Z[ii,j]=sn*Y[:,0]+c*Y[ii,j]
 Z[~use]=rest[~use];Q[~use]=qq[~use]
 ratechange=R0[ii,a0]-np.where(use,R1[ii,s],R0[ii,choice])
 def scores(z,f):
  return ratechange+h[:,0]*(((p[:,:,f]-orig)**2-(p[:,:,f]-z)**2).sum(1))
 exact=scores(Z,0);assert np.allclose(exact,v.min(1)-y.min(1),atol=2e-7)
 z=np.rint(Z);qcf=(Q!=qold).any(1)
 approx=scores(z,0);post=scores(z,1);raw=scores(z,2)
 # Q12 matrix and ties away from zero
 cq=np.rint(c*4096);sq=np.rint(sn*4096)
 def rnd(u):return np.sign(u)*np.floor((np.abs(u)+2048)/4096)
 q12=Z.copy();q12[use,0]=rnd(cq*Y[:,0]-sq*Y[ii,j])[use]
 q12[ii[use],j[use]]=rnd(sq*Y[:,0]+cq*Y[ii,j])[use]
 q12=np.clip(q12,-32768,32767)
 # Fixed candidate re-evaluation without the old identity option if Q12 took the same label.
 mean=lambda r:100*r.sum()/b
 record=dict(i=i,name=nm,diff=mean(exact),R=mean(ratechange),D=mean(exact-ratechange),integer=mean(approx),post=mean(post),raw=mean(raw),Q12=mean(scores(q12,0)),Q12post=mean(scores(q12,1)),neg=int(sum(approx< -1.e-7)),wordSwitch=int(qcf.sum()),pairmoves=int(np.any(q12!=orig,1).sum()),maxamp=np.max(abs(q12)),active=int(use.sum()))
 return record
def task(i):return [study(i,k)for k in ('X1','X2','X3')]
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:q=sum(ex.map(task,range(6,32)),[])
 save('path',q)
 for key,ix in groups.items():
  m=[a for a in q if a['i']in ix and a['name']=='X2']
  print(key,np.round([np.mean([z[l]for z in m])for l in ['diff','R','D','Q12','Q12post','raw']],6))
