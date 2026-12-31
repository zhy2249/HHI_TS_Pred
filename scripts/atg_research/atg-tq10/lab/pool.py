from price import *
from longpack import large
lib.collective.argtypes=init+[ci,pp,ci,pp,pp,pp];lib.collective.restype=None
TICK=np.array([0,-2,2,-4,4,-8,8,-12,12,-16,16,-24,24,-32,32],'i4')
def collective(p,h,mode,field=0,kind=0,rho=1.,trust=0.,tv=TICK,schemes=range(10)):
 tv=np.array(tv,'i4');ids0=np.array(schemes,'i4');n=len(h)
 assert p.shape==(n,16,14)and p.flags.c_contiguous and h.flags.c_contiguous and p.dtype==h.dtype==np.float64 and np.all((h[:,2]>=4)&(h[:,2]<=16))
 c=np.empty((n,len(ids0),len(tv),2,4));d=np.empty((n,len(tv),4))
 lib.collective(n,*ptr(p,h,rate),mode=='occupied',field,kind,rho,trust,len(tv),*ptr(tv),len(ids0),*ptr(ids0,c,d))
 chk=c.min(3)
 assert np.allclose(chk[:,0:1],chk,atol=1e-6)
 return c,d
def calc(job):
 i,mode=job;p,h=large(i,mode);b=int(points()[i-6]['whole_bits']);sc=100/b
 rs=[];stats=[];obs=[]
 for fr in range(0,len(h),5000):
  h0=h[fr:fr+5000];c,d=collective(p[fr:fr+5000],h0,mode)
  z=(c[:,:,0]+d[:,None,0,None,:]).min(3)
  V=z.min(2)[:,:,None]
  assert np.allclose(V,V[:,0:1]) and V.max()<1e50
  gap=abs(z[:,:,0]-z[:,:,1]);t=np.maximum(0,1-gap)
  # cost with explicit independent best action, original basis remains available
  oracle=V[:,0,0]-(c[:,0,0].min(1)+d.min(1)).min(1)
  opp=(c[:,:,0]+d.min(1)[:,None,None,:]).min(3)
  flip=np.maximum(0,V[:,:,0]-np.where(z[:,:,0]<z[:,:,1],opp[:,:,1],opp[:,:,0]))
  stats.append(np.stack([(gap<=1).sum(0),(gap<=.25).sum(0),t.sum(0),flip.sum(0),np.full(10,oracle.sum()),(z[:,:,1]<z[:,:,0]).sum(0),(gap>=1.e50).sum(0)]))
  outv=[]
  for mode0 in range(3):
   # rotate carriers only, target only, both (one angle shared), only under the selected label
   qs=((c if mode0!=1 else c[:,:,0:1])+(d[:,None,:,None,:] if mode0!=0 else d[:,None,0:1,None,:])).min(4)
   for bit in [0,1]:
    used=qs[:,:,:,bit];other=z[:,:,1-bit,None]
    score=V-np.minimum(used,other)
    frd=np.clip(1+V-np.maximum(used,other),0,1)-t[:,:,None]
    outv.append(np.stack([score.sum(0),frd.sum(0),np.minimum(0,score).sum(0),np.maximum(0,score).sum(0)]))
  rs.append(np.stack(outv))
 z=sum(stats)
 for j,q in enumerate(z.T):
  obs.append(dict(i=i,mode=mode,tag=j,tu=len(h),within=q[0]/len(h),quarter=q[1]/len(h),F=q[2]*sc,flip=q[3]*sc,oracle=q[4]*sc,frac=q[5]/len(h),blocked=q[6]/len(h)))
 return obs,sum(rs)*sc
def report():
 for mode in ['fixed','occupied']:
  y=np.load(cache/f'joint{mode}.npy')
  print(mode)
  for part in ['learn','select']:
   s=y[np.array(ids(part))-6].mean(0)
   for k in (0,1):
    ix=np.unravel_index(np.argmax(s[:,k,:,1:]),s[:,k,:,1:].shape);a,l,t=ix
    print(part,k,a,l,TICK[t+1],np.round(s[a,:,l,t+1],6))
if __name__=='__main__':
 obs=[]
 for mode in ['fixed','occupied']:
  with ProcessPoolExecutor(4)as ex:w=list(ex.map(calc,it.product(ids('learn','select'),[mode])))
  obs+=sum([q[0]for q in w],[]);np.save(cache/f'joint{mode}.npy',np.stack([q[1]for q in w]))
 save('pools',obs);report()
