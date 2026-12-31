import math
from packed21 import *
def load(part):
 a=np.fromfile(work21/(part+'.gram'),dtype='<f8').reshape(48,-1)
 assert a.shape==(48,256+256*256+2)
 assert tab21('transfer_'+part)==tab21('mom_'+part)
 g=a[:,:256]
 u=a[:,256:-2].reshape(48,256,256)
 h=np.tril(u)+np.tril(u,-1).transpose(0,2,1)
 n=a[:,-1];s=a[:,-2]
 assert n.sum()==sum(int(v['writes'])for v in tab21('mom_'+part))
 assert np.max(abs(h[:,np.arange(256),np.arange(256)]-u[:,np.arange(256),np.arange(256)]))<1.e-9
 assert np.min(np.linalg.eigvalsh(h))>-1.e-5
 den=100/math.log(2)/sum(int(v['bits'])for v in co.values()if v['part']==part)
 return n,s,g,h,den
def initial():
 data=np.fromfile(work18/'Wave18.bin','u1')[-1152:]
 drift=np.stack([data&15,data>>4],axis=1).astype(int).reshape(144,16)[:96].reshape(48,2,16).transpose(0,2,1)
 v=fit21()[0].reshape(48,16,2).astype(float)
 return np.stack([2.5+v[:,:,0]/8+v[:,:,1]/4,v[:,:,1]/4],2),(drift-8)*13
def emit():
 n,s,g,h,w=load('train')
 u=np.diagonal(h,axis1=1,axis2=2).reshape(48,16,16)
 print('weights',n.sum(),s.sum(),w)
 print('all',np.round(u.sum((0,1)),3));print('per',np.round(np.median(u,axis=(0,1)),3))
 print('grad',np.round(abs(g.reshape(48,16,16)).sum((0,1)),2))
 t,d=initial()
 print(t.min((0,1)),t.max((0,1)))
if __name__=='__main__':emit()
def vectorize(tr,feature,extras,ridge,mu,minimum,signal):
 # 16 signed components, design coordinates per lane chosen jointly
 n,s,g,h,den=tr
 use=np.array([0,feature]+list(extras),dtype=int)
 m=len(use)
 ids=(np.arange(16)[:,None]*16+use[None,:]).ravel()
 z0=np.arange(16)*16+15
 A=h[:,ids[:,None],ids];b=h[:,ids[:,None],z0].sum(axis=-1)
 G=g[:,ids]
 ref=np.zeros((48,16,m));k,d=initial()
 ref[:,:,:2]=k
 for j,col in enumerate(use):
  if col in (5,6,7,8):ref[:,:,j]=d[:,:,(col-5)%2]
  if col in (9,10)and not (set(extras)&{5,6,7,8}):ref[:,:,j]=d[:,:,(col-9)]
 ref=ref.reshape(48,-1)
 diag=np.diagonal(A,axis1=1,axis2=2).copy()
 norm=diag.mean(0)
 P=diag*ridge+norm*minimum+1.e-10
 M=A+np.eye(len(ids))*P[:,None,:];f=b+P*ref+signal*mu*G
 U=np.linalg.solve(M,f[:,:,None])[:,:,0]
 res=np.zeros((48,256))
 res[:,ids]=U;res[:,z0]=-1
 return res,ids,A,b,G,P,M,f
def project_score(tr,w):
 n,s,g,h,den=tr
 return den*((w*g).sum(1)-.5*np.einsum('ni,nij,nj->n',w,h,w))
def proj_options():
 return {'delay':(5,6),'total':(7,8),'early':(9,10),'split':(5,6,11,12),'reuse':(7,8,11,12),
         'fast':(9,10,11,12),'earlyDC':(9,10,11,12,13,14),'rich':(5,6,9,10,11,12,13,14)}
def continuous():
 tr=load('train');te=load('select');rows=[];details=[]
 for feat in [1,2,3,4]:
  for name,e in proj_options().items():
   for weight in (0.,.25,.55,1.0):
    w=vectorize(tr,feat,e,.08,1.,.003,weight)[0]
    a=project_score(tr,w);b=project_score(te,w)
    rec=dict(mode=name,feature=feat,weight=weight,fit=a.sum(),dev=b.sum(),bad=b.min(),peak=abs(w).max(),wins=(b>0).sum())
    rows.append(rec);details.append(dict(**rec,**{'g'+str(i):v for i,v in enumerate(b)}))
 save21('targets',rows);save21('target_groups',details)
 for k,e in proj_options().items():
  print(k,*[round(max(v['dev']for v in rows if v['mode']==k and v['feature']==j),6)for j in [1,2,3,4]])
