from basis23 import *
def initw():
 x=np.fromfile(work23/'start.f32','<f4').reshape(-1,47*48+384)
 m=np.fromfile(work23/'masks.u16','<u2').reshape(-1,47)
 assert len(m)==len(x)==len(tab23('start'))
 return x,m
def make(z,mask):
 s=z[:47*48].reshape(47,3,16).astype(float)
 d=z[47*48:].astype(float)
 def u(a,scale):return np.clip(np.rint(a/scale),0,255).astype('u1')
 def v(a,scale):return np.clip(np.rint(a/scale),-127,127).astype('i1')
 t=v(s[:,0,:],U0*64).view('u1')
 g=u(s[:,1,:],UG*64);h=u(s[:,2,:],UG*16)
 b=v(d,8192*U0/32)
 out=np.c_[t,g,h,np.asarray(mask.copy(),dtype='<u2').view('u1').reshape(-1,2)].tobytes()+b.tobytes()
 assert len(out)==2734
 return out
def write(name,a):
 with (work23/(name+'.int')).open('wb')as f:f.write(b''.join(a));f.flush();os.fsync(f.fileno())
if __name__=='__main__':write('basis',[make(x,m)for x,m in zip(*initw())])
