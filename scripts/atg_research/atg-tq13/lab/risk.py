"""An audit of the oracle sensitivity to an exact step side index, with entire titles held out."""
from stream import *
def one(i):
 t,a,u,first,R,h,w=arrays(i);j,n,s,y,d,e,sg=a.T
 x=(n<=8);o=np.minimum(7,n-1)+8*(first+2*t[u,5])
 k=(16*o+R['tri'])[x];scale=h[u[x]];mass=w[u[x]]
 keys,ix=np.unique(np.c_[k,scale],axis=0,return_inverse=True);g=ix.ravel()
 p=np.stack([np.bincount(g,v)for v in [np.ones(len(k)),mass,mass*d[x],mass*e[x]]],1)
 return np.c_[keys,p]
def main():
 with ProcessPoolExecutor(3)as ex:z=list(ex.map(one,ids()))
 a=np.vstack(z);v=np.repeat(np.arange(26),list(map(len,z)));q=np.array([t['title']for t in src()])
 keys,ix=np.unique(a[:,:2],axis=0,return_inverse=True);ix=ix.ravel()
 r=[];xv=np.zeros((26,len(keys),4))
 xv[v,ix,:]=a[:,2:]
 for i in range(26):
  m,b,p,l=xv[i].T
  x=xv[q!=q[i]].sum(0);h,w,t,u=x.T
  slope=np.sign(t)*np.where(t*u>0,np.minimum(abs(t),abs(u)),0)/np.maximum(w,1e-12)
  for minimum in (0,16,128,1024):
   z0=np.where(h>=minimum,np.sign(slope)*np.floor(abs(slope)+.5),0.)
   z0=np.clip(z0,-np.floor(keys[:,1]/8),np.floor(keys[:,1]/8))
   live=b>0
   # old integer center is at least floor(step)-1; shift capped to one eighth
   r.append(dict(i=i+6,minimum=minimum,seen=int(np.sum(live&(h>0))),cells=int(live.sum()),used=int(np.sum((z0!=0)&live)),local0=np.sum(z0*(2*p-b*z0)),post0=np.sum(z0*(2*l-b*z0)),mass=np.sum(m*(z0!=0)),single=int(np.sum(m==1)),nz=int(m.sum())))
 write('step',r);t=average(r,'stepmean',['minimum'],['seen','cells','used','local0','post0','mass','single','nz'])
 for k in t:
  if k['split']in ('LB21','L26'):print(k['split'],k['minimum'],np.round([k[x]for x in ['local0','post0','cells','single','used']],6))
if __name__=='__main__':main()
