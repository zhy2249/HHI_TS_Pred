from measured import *
from rays import *
def pulse(k):
 for j,h,t,lam,c in match(k):
    p,x,y,w,l,qp,L,nz,intra=h[:9];n=l*w
    pre=t[:,1];error=t[:,0]-np.clip(pre+t[:,2],0,1023)
    s=t[:,6];fe=fwd(error.reshape(l,w)).ravel();S=np.sqrt(n)/32;ac=t[:,4]*S
    step=2**((qp-4+1)/6)/2
    q=t[:,3]
    m=abs(q);st=0
    for i in range(L,-1,-1):
       ix=s[i]
       if not m[ix]:
           st=((st&1)<<1)^(st>>1);continue
       group=s[(i//16)*16:(i//16+1)*16]
       around=np.count_nonzero(m[group]);tail=(i==L)
       u,v=ix//w,ix%w
       density=sum(int(m[f*w+g]>0)for f in range(max(0,u-1),min(l,u+2))for g in range(max(0,v-1),min(w,v+2)))
       E=np.sign(q[ix])*fe[ix]
       yield [j,intra,L,nz,n,i,m[ix],st&1,tail,around,density,v/w+u/l,E/step,step*step/lam,ac[ix]/step]
       st=((st&1)<<1)^((st>>1)^(int(m[ix])&1))
def report(k):
    f=R/'rays'/(k+'-pulses.npy')
    if not f.exists():np.save(f,np.array(list(pulse(k))))
    x=np.load(f);B=int(cat[k]['bits'])
    print(k)
    for a,z in enumerate([(x[:,6]==1)&(x[:,7]==0),(x[:,6]==1)&(x[:,7]==1),x[:,6]>=2]):
       y=x[z];print('class',a,len(y))
       for feature,bounds in [(8,[0]),(10,[1,2,4]),(11,[.25,.5,1]),(9,[1,3,8])]:
         index=np.searchsorted(bounds,y[:,feature])
         u=np.bincount(index,y[:,12]*y[:,13]);v=np.bincount(index,y[:,13])
         print(feature,np.round(u/(v+1e-10),3),round(float(np.sum(u*u/(v+1.e-10))*100/B),3))
if __name__=='__main__':
 for k in keys:report(k)
