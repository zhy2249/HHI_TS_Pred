from measured import *
from rays import *
import math
def flux(x,a,m):
    u=np.zeros_like(x)
    for i in [0,1]:
        g=np.diff(x,axis=i)
        if m==0:s=g
        elif m==1:s=g/(1+(g/a)**2)
        elif m==2:s=g/np.sqrt(1+(g/a)**2)
        elif m==3:s=np.clip(g,-a,a)
        elif m==4:s=g/(1+(g/a)**2)**2
        elif m==5:s=g*np.exp(-0.5*(g/a)**2)
        else:raise ValueError
        u+=np.diff(s,axis=i,prepend=0,append=0)
    return u
def observe(k):
    rows=[]
    for j,h,t,lam,c in match(k):
        p,x,y,w,l,qp,L,nz,intra=h[:9];n=l*w
        r0=t[:,2].astype(float).reshape(l,w);p=t[:,1].astype(float).reshape(l,w);full=p+r0
        err=(t[:,0].reshape(l,w)-np.clip(full,0,1023))
        fe=fwd(err).ravel()
        label=t[:,3].astype(float)
        masks=np.stack([(label==0),(abs(label)==1),(abs(label)>1)],axis=0)
        masks[:,0]=0
        step=2**((qp-12-4+1)/6)/2
        vals=[]
        for z in [p,full,r0]:
         for typ in [0,1,2,4]:
          for a in ([1.]if not typ else [.5,1.,2.]):
            v=fwd(flux(z,a*step,typ)).ravel()
            aa=masks@(v*fe);bb=masks@(v*v)
            vals.append(np.stack([aa/lam,bb/lam],axis=-1))
        rows.append(vals)
    u=np.array(rows)
    np.save(R/'rays'/(k+'-field.npy'),u)
    return u
def summary(k):
    f=R/'rays'/(k+'-field.npy')
    v=np.load(f)if f.exists()else observe(k)
    a,b=v.sum(0).transpose(2,0,1);tot=np.array(cat[k]['bits'],float)
    e=a/(b+1e-10);v=100*e*a/tot
    return e,v
if __name__=='__main__':
 e,v=zip(*(summary(k)for k in keys))
 for m,x in enumerate(np.mean(v,axis=0)):
    print(m,np.around(x,4),np.round(x.sum(),4),np.around(np.mean(e,axis=0)[m],3))
