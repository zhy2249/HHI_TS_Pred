from packets import *
import ctypes as ct
lib=ct.CDLL(str(F/'lab/angles.so'))
pp=ct.c_void_p;ci=ct.c_int;cd=ct.c_double
init=[ci,pp,pp,pp,ci,ci,ci,cd,cd]
lib.matrices.argtypes=init+[ci,pp,pp];lib.path.argtypes=init+[pp,pp,pp]
lib.matrices.restype=lib.path.restype=None
ticks=np.array([0,-1,1,-2,2,-4,4,-8,8,-12,12,-16,16,-24,24,-32,32],'i4')
def ptr(*args):return [a.ctypes.data for a in args]
def setup(p,h,mode,field=0,kind=0,rho=1.,trust=0.):
 assert all(a.flags.c_contiguous and a.dtype==np.float64 for a in [p,h,rate])
 assert p.shape==(len(h),6,14) and h.shape[1]==14 and np.isin(h[:,2],[4,6]).all()and np.isin(h[:,3],range(4)).all()
 assert p[:,:,5].min()>=0 and p[:,:,5].max()<80
 assert mode in ['occupied','fixed'] and not(mode=='occupied'and field==2)
 return [len(p),*ptr(p,h,rate),int(mode=='occupied'),field,kind,rho,trust]
def matrices(p,h,mode,t=ticks,**opts):
 t=np.ascontiguousarray(t,'i4');a=np.empty((len(p),len(t),4,2))
 lib.matrices(*setup(p,h,mode,**opts),len(t),*ptr(t,a))
 assert np.all(np.isfinite(a))and a[:,:,:,1].max()<1.e50 and a[:,:,:,0].min(2).max()<1.e50
 return a
def path(p,h,mode,selector,**opts):
 sel=np.ascontiguousarray(selector,'i4');assert sel.shape==(len(p),3)and np.isin(sel[:,2],range(4)).all()
 a=np.empty((len(p),3));m=np.empty((len(p),6),'i4')
 lib.path(*setup(p,h,mode,**opts),*ptr(sel,a,m))
 assert np.allclose(a[:,0],a[:,1]+a[:,2]);return a,m
def calc(job):
 i,mode=job;p,h=get(i,mode)
 a=matrices(p,h,mode)
 np.save(cache/f'mat{mode}{i}.npy',a)
 return i
if __name__=='__main__':
 with ProcessPoolExecutor(5)as w:print(list(w.map(calc,it.product(ids('learn','select'),['fixed','occupied']))))
