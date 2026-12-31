from field import *
def steer(u,step,l=1,z=1):
 o=np.zeros_like(u)
 for h,w in [(1,0),(0,1)]if l==1 else [(1,1),(1,-1)]if l==2 else [(l-1,0),(0,l-1)]:
    a=o[:o.shape[0]-h,max(0,-w):o.shape[1]-max(0,w)];b=o[h:,max(w,0):o.shape[1]-max(-w,0)]
    g=u[h:,max(w,0):u.shape[1]-max(-w,0)]-u[:u.shape[0]-h,max(0,-w):u.shape[1]-max(0,w)]
    v=g/(1+(g/(z*step))**2);a+=v;b-=v
 return o
def curvature(u,step,v):
 o=np.zeros_like(u)
 for i in [0,1]:
    t=np.diff(u,n=2,axis=i)
    s=t/(1+(t/(step*v))**2)
    o-=np.diff(np.pad(s,((2,2),(0,0))if i==0 else ((0,0),(2,2))),n=2,axis=i)*.25
 return o
def test(k):
 out=[]
 for _,h,t,lam,c in match(k):
    p,x,y,w,l,qp,L,nz,intra=h[:9];n=l*w
    r0=t[:,2].astype(float).reshape(l,w);p=t[:,1].astype(float).reshape(l,w);full=p+r0
    err=(t[:,0].reshape(l,w)-np.clip(full,0,1023));fe=fwd(err).ravel()
    label=t[:,3].astype(float);zero=label==0;unit=abs(label)==1;other=abs(label)>1
    masks=np.stack([zero,unit,other],axis=0);masks[:,0]=0
    step=2**((qp-12-4+1)/6)/2
    A=np.stack([fwd(v).ravel()for v in [err,steer(full,step,1,1.5),steer(full,step,2,1.5),steer(full,step,3,1.5),curvature(full,step,2.),steer(p,step,1,1.5),steer(r0,step,1,1.5),steer(full,step,1,.75),steer(full,step,1,3.),-np.sign(label.reshape(l,w))*step]],axis=1)
    out.append(np.stack([A[m].T@A[m]/lam for m in masks]))
 return np.array(out)
def report(k):
 p=R/'rays'/(k+'-atoms.npy')
 if not p.exists():np.save(p,test(k))
 f=np.load(p);z=f.sum(0)
 print(k)
 for axes in [[1],[1,2,3],[1,2,4],[1,2,3,4,5,6,7,8,9]]:
    r=z[:,axes,0];G=z[:,axes][:,:,axes]
    c=np.stack([np.linalg.lstsq(b,y,rcond=1e-7)[0]for b,y in zip(G,r)])
    if len(axes)<8:print(np.array2string(c.ravel(),precision=3),end=' ')
    print(np.round((r*c).sum(1)*100/int(cat[k]['bits']),4))
if __name__=='__main__':
 for k in keys:report(k)
