from identified21 import *
def options():
 v=proj_options().copy()
 v.update(dc=(13,14),empty=(),fresh=(9,10,13,14),tap=(11,12,13,14),dual=(7,8,11,12,13,14),offset=(7,8,13,14),extra=(5,6,9,10),complete=(7,8,9,10,11,12,13,14))
 return v
def scale(wide):
 if wide:return [0]*5+[2]*6+[1]*4+[0]
 return [0]*5+[16]*6+[4,4,8,8,0]
def solve21(tr,shape,feature,weight,reg=.08,small=.003,wide=False):
 extra=options()[shape];axes=[0,feature,*extra]
 x,ids,R,f,G,P,M,t=vectorize(tr,feature,extra,reg,1.,small,weight)
 z=x[:,ids].copy()
 scale0=scale(wide)
 l=len(axes);m=len(ids)
 # parameters are two Q3 signed bytes plus pairs of fixed-gain signed integers
 transform=np.eye(l);transform[:2,:2]=np.array([[.125,.125],[0,.125]])
 for i in range(2,l):transform[i,i]=scale0[axes[i]]
 T=np.kron(np.eye(16),transform)
 y=z@np.kron(np.eye(16),np.linalg.inv(transform)).T
 p=np.clip(np.rint(y),-127 if wide else -8,127 if wide else 7)
 B=np.clip(np.rint(y[:,1::l]),-116,116)
 p[:,1::l]=B
 p[:,0::l]=np.clip(np.rint(y[:,0::l]),np.maximum(-116,-116-2*B),np.minimum(116,116-2*B))
 H=T.T@M@T;u=t@T
 cost=np.einsum('bkj,bj->bk',H,p)-u
 for epoch in range(5):
  for j in (range(m) if epoch%2==0 else reversed(range(m))):
   a=p[:,j]-cost[:,j]/H[:,j,j]
   if j%l==0:
    b=p[:,j+1]
    q=np.clip(np.rint(a),np.maximum(-116,-116-2*b),np.minimum(116,116-2*b))
   elif j%l==1:
    b=p[:,j-1]
    q=np.clip(np.rint(a),np.ceil((-116-b)/2),np.floor((116-b)/2))
   else:q=np.clip(np.rint(a),-127 if wide else -8,127 if wide else 7)
   delta=q-p[:,j];p[:,j]=q;cost+=delta[:,None]*H[:,j]
 x[:,ids]=p@T.T
 b=p.reshape(48,16,l)
 assert np.max(abs(b[:,:,0]+2*b[:,:,1]))<=116 and np.max(abs(b[:,:,0]))<=116
 control=np.zeros((48,16,16),dtype='i2')
 control[:,:,:2]=b[:,:,:2]
 for j0,col in enumerate(extra):control[:,:,col]=b[:,:,2+j0].astype(int)*scale0[col]
 return x,control
def fit(label,experiments,flags=None):
 tr=load('train');de=load('select')
 buf=bytearray();meta=[]
 for i,spec in enumerate(experiments):
  name,feat,lam,reg,modes=spec
  cost,ctrl=solve21(tr,name,feat,lam,reg,wide=bool(modes))
  key=f'{name}_{feat}_{int(lam*100)}_{int(reg*100)}_{modes}'
  info=np.array([feat]+[int(j in options()[name])for j in range(1,16)],dtype='<i2')
  record=info.tobytes()+ctrl.astype('<i2').tobytes();buf+=record
  meta.append(dict(tag=key,idx=i,name=name,feature=feat,data=lam,ridge=reg,wide=modes,fit=project_score(tr,cost).sum(),dev=project_score(de,cost).sum(),sha=hashlib.sha256(record).hexdigest()))
 with (work21/(label+'.ctrl')).open('wb')as f:f.write(buf);f.flush();os.fsync(f.fileno())
 save21(label+'_plans',meta)
 for r in meta:print(r['tag'],round(r['dev'],6))
def base():
 s=[(k,1,.55,.08,0)for k in options()]
 for k in ['total','dual','earlyDC','rich']:
  s.extend((k,j,.55,.08,0)for j in [2,3])
  s.extend([(k,1,.55,.08,1),(k,1,0.,.08,0)])
 return s
if __name__=='__main__':fit('law',base())
