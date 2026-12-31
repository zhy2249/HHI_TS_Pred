from group11 import *
from stats11 import *
def kernel(off):
 G=np.zeros((49,64));H=np.zeros((49,64,64))
 for i,g,h,b in readx('train',off):G+=g;H+=h
 v=np.zeros((0,49,64));names=[];data=[]
 for name,idx in [('all',list(range(32))),('head',list(range(16))),('hidden',[0,1,2,3,4,5,6]+list(range(16,32))),('sum',[0,1,2,3,4,5,6]),('inner',list(range(8,32)))]:
  for excl in ([False,True]if name in ('all','head')else [True]):
   for penalty in ([.1,.5,1.] if name=='all'else [.5]):
    take=[t for t in idx if not(t==7 and excl)and not(t==5 and off&1)]
    m=np.array(take+[t+32 for t in take]);p0=H[:,m[:,None],m]
    coef=solve(p0,G[:,m],penalty)
    v0=np.zeros((49,64));v0[:,m]=coef
    names.append(dict(index=len(data),width=len(take),group=name,before=excl,lam=penalty))
    data.append(v0)
 q=np.stack(data);path=work11/f'cost{off}.bin'
 with path.open('wb')as f:q.astype('f').tofile(f);f.flush();os.fsync(f.fileno())
 save11(f'cost{off}',names)
if __name__=='__main__':
 for i in [0,1]:kernel(i)

