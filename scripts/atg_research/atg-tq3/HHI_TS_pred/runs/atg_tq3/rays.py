from blocks import *
from functools import lru_cache
@lru_cache(None)
def dct(n):
 c=np.arange(n)
 u=(2/n)**.5*np.cos(np.pi*c[:,None]*(c+.5)/n)
 u[0]/=np.sqrt(2.)
 return u
def fwd(x):
 return dct(x.shape[0])@x@dct(x.shape[1]).T
def family(y):
 p=y.astype(float)
 a=np.pad(p,1,mode='edge');l=a[1:-1,:-2];r=a[1:-1,2:];t=a[:-2,1:-1];b=a[2:,1:-1]
 h=r-l;v=b-t
 return (p,h,v,l+r+t+b-4*p, np.hypot(h,v))
def norms(k):
 arr=[]
 for i,(h,t) in enumerate(blocks(k)):
    poc,x,y,w,height,qp,L,nz,intra,mapped,pc,sbt,ibc,merge,aff,depth=h
    s=tuple([int(height),int(w)]);n=w*height
    scan=t[:,6]
    A=np.stack([fwd(o).ravel()[scan] for o in family(t[:,1].reshape(s))],axis=1)
    x0=t[:,0]-t[:,1];x0=fwd(x0.reshape(s)).ravel()[scan];x0[0]=0
    err=t[:,0]-np.clip(t[:,1]+t[:,2],0,1023);e0=fwd(err.reshape(s)).ravel()[scan];e0[0]=0
    row=[i,poc,intra,mapped,pc,sbt,ibc,merge,aff,w,height,qp,nz,L]
    for lo in (1,3,6):
      v=x0[lo:];e=e0[lo:];B=A[lo:]
      den=v@v;er=e@e
      T=B.T@v;z=B.T@e
      q0=(B*B).sum(axis=0);proj=T*T/np.maximum(q0,1e-12)
      proj_e=z*z/np.maximum(q0,1e-12)
      Q,d,_=np.linalg.svd(B,full_matrices=False);p=Q[:,d>1.e-6];m=p.shape[1]
      obs=np.sum((p.T@v)**2);res=np.sum((p.T@e)**2)
      base=v[:m]@v[:m];star=e[:m]@e[:m]
      arr.append(row+[lo,den,er,m,den*m/(n-lo),er*m/(n-lo),obs,res,base,star,*proj,*proj_e, float(proj.max()),float(proj_e.max())])
 return np.array(arr)
def print_table(rows):
 a=np.vstack(rows)
 for group in [1,0]:
    for l in (1,3,6):
      u=a[(a[:,2]==group)&(a[:,14]==l)]
      v=u.sum(0)
      den=v[15];err=v[16]
      print('intra',group,'lo',l,len(u),'src% rnd/obs/low',np.around(v[[18,20,22]]/den*100,2),'err% rnd/obs/low',np.around(v[[19,21,23]]/err*100,2))
      print('single src',np.round(v[24:29]/den*100,2),'single err',np.round(v[29:34]/err*100,2))
if __name__=='__main__':
 p=R/'rays';p.mkdir(exist_ok=True)
 for scope in ('main','hold'):
    rows=[]
    for k,q in cat.items():
        if q['scope']!=scope or int(q['qp'])not in(27,37):continue
        a=norms(k)
        np.save(p/(k+'.npy'),a);rows.append(a)
    print(scope);print_table(rows)
