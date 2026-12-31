from family import *
lib.atoms.argtypes=init+[pp,ci,pp,ci,ci,pp];lib.atoms.restype=None
shapes=np.array([[0,0]]+[[j,k] for j in range(5)for u in [1,2,4,8,12]for k in [-u,u]],'i4')
def compute_atoms(p,h,mode,sub=1,sh=shapes,exact=1,**opts):
 mat=matrices(p,h,mode,t=[0],**opts)[:,0]
 pref=np.ascontiguousarray(mat[:,:,0]);tab=np.empty((len(p),9*sub*len(sh)+1))
 sh=np.ascontiguousarray(sh,'i4')
 lib.atoms(*setup(p,h,mode,**opts),pref.ctypes.data,len(sh),sh.ctypes.data,sub,exact,tab.ctypes.data)
 z=tab[:,:-1].reshape(len(p),9*sub,len(sh));extra=tab[:,-1]
 ref=mat.sum(-1).min(1)
 assert np.allclose(ref,np.minimum(z[:,:,0].min(1),extra),atol=1e-6)
 return z,extra,ref
def fieldstats(a,ex,v,b=1):
 n,c,k=a.shape;best=a[:,:,0].argmin(1);vr=np.zeros((n,c),bool);vr[np.arange(n),best]=(a[:,:,0].min(1)<ex-1.e-8)
 gap=a-v[:,None,None];old=gap[:,:,:1]
 loss=np.maximum(a-a[:,:,:1],0)*vr[:,:,None]
 win=np.maximum(0,-gap);win[win<1e-8]=0
 free=((b-gap.clip(0,b))-(b-old.clip(0,b)))*(~vr)[:,:,None]
 c0=a[:,:,0].copy();c0[vr]=1e60;second=np.minimum(c0.min(1),ex)
 capped=np.minimum(loss,second[:,None,None]-v[:,None,None])
 return [x.sum(0) for x in (win,free,loss,capped)]
def stats(job):
 i,mode,sub=job;p,h=get(i,mode);B=int(points()[i-6]['whole_bits'])
 q=np.zeros((2,4,9*sub,len(shapes)))
 for a in range(0,len(h),2000):
  z,e,v=compute_atoms(p[a:a+2000],h[a:a+2000],mode,sub)
  for t in [0,1]:
   m=h[a:a+2000,4]==t
   if np.any(m):q[t]+=np.stack(fieldstats(z[m],e[m],v[m]))
 return q*100/B
def mkmodel(y,name):
 win,F,L,cap=y.transpose(1,0,2,3)
 score={'F':F,'net':win-cap,'joint':win-cap+F*.25,'defend':F-4*L,'frozen':win-L,'safe':np.where(win>=L,F,-np.inf),'linear':np.where(shapes[:,0]==0,win-cap+F*.25,-np.inf)}[name]
 return score.argmax(-1)
def train():
 for mode in ('fixed','occupied'):
  for sub in (1,2):
   with ProcessPoolExecutor(4) as f:y=np.stack(list(f.map(stats,[(i,mode,sub)for i in ids('learn','select')])))
   np.save(cache/f'atom{mode}{sub}.npy',y)
   for n in ['F','net','joint','safe','linear']:
    m=mkmodel(y[:12].mean(0),n)
    print(mode,sub,n,int((m!=0).sum()),*[np.round((lambda w,F,d,c:[w-c,F,d])( *np.take_along_axis(t.mean(0),m[:,None,:,None],3).sum((0,2,3))),6) for t in [y[:12],y[12:]]],flush=True)
if __name__=='__main__':train()
