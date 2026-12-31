from shared21 import *
def discrete21(tr,shape,feature,wanted,reg=.08,small=.003,wide=False):
 extra=options()[shape];axes=[0,feature,*extra]
 x,ids,R,f,G,P,M,t=vectorize(tr,feature,extra,reg,1.,small,0.)
 z=wanted[:,ids].copy()
 t=np.einsum('bij,bj->bi',M,z)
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

def dynamic(keys,label='shared'):
 out=bytearray();plans=[];tr=load('train')
 base=np.fromfile(work21/'tangent.base','<f8',offset=48).reshape(-1,2,48,256)
 for key in keys:
  p=stats(key,'train',tr)
  for j0,idx in enumerate(labels[key]):
   kind,f=sources()[idx]
   tests=['global','combined','axis','task']if idx in (0,1,2,3,4,5) else ['global','combined']
   for name in tests:
    q=coef(p[:,j0],name,0. if name=='global' else .12)
    lam=amount(q)
    A=base[idx,0]+base[idx,1]*np.repeat(lam,16,axis=1)
    w,ctrl=discrete21(tr,kind,f,A)
    mode=np.array([f]+[int(col in options()[kind])for col in range(1,16)],dtype='<i2')
    buf=mode.tobytes()+ctrl.astype('<i2').tobytes()
    info=dict(tag=kind+'_'+str(f)+'_'+name,idx=len(plans),basis=idx,focus=name,kind=kind,feature=f,continuous=measure(p[:,j0].sum(0),q)*tr[-1],local=project_score(tr,w).sum(),alpha=lam.mean(),sha=hashlib.sha256(buf).hexdigest())
    out.extend(buf);plans.append(info)
 with (work21/(label+'.ctrl')).open('wb')as h:h.write(out);h.flush();os.fsync(h.fileno())
 save21(label+'_plans',plans)
 return plans
if __name__=='__main__':dynamic(list(labels))
