from reader import *
from score import combine
L=ct.CDLL(str(root/'lab/history9.so'));L.adaptive.argtypes=lib.minimize.argtypes;L.adaptive.restype=None
def stage9(s,t):
 a,X,r,q,z,e,f,p,pair,side=s;n,h,w=X.shape;V,H=geometry(h,w,t);x=I(fwd(X,V,H))
 m=np.empty((n,16,h,w),'i4');y=np.empty_like(m);j=np.empty((n,16,4),'f8')
 d=F(step(a));wt=F(h*w/1024/lam(a));g,k,v,last0=setup(a,w,h);m0=int(t!=0)
 L.adaptive(n,h*w,*addr(x,d,wt,g,k,rate9,last0,v),m0,1.,1,*addr(m,y,j))
 ch=np.empty_like(j);u0=np.repeat(g,16)
 lib.charge(n*16,w*h,*addr(m,u0,k,v,rate,rate9,last0,ch))
 assert np.allclose(j[:,:,1],ch[:,:,1])and (ch[:,:,2]==np.arange(16)%4).all()
 assert (j[:,:,2]>=m0).all()and (label(m.reshape(n*4,4,h,w),4).reshape(n,16)==np.arange(16)//4).all()
 cost=((x[:,None]-y).astype(float)**2).sum((2,3))*wt[:,None]
 assert np.allclose(cost+j[:,:,1],j[:,:,0])
 dx=(inv(y,V,H)-r[:,None]).astype(float)
 dot=lambda r0:np.einsum('bijk,bjk->bi',dx,r0)/lam(a)[:,None]
 d=X-r;raw=np.einsum('bijk,bijk->bi',dx,dx)/lam(a)[:,None]-2*dot(d)
 l=j[:,:,2].astype(int);u=j[:,:,3];nr=np.count_nonzero(m,axis=(2,3))
 fee=ch[:,:,0]+flags(a,u,l)[:,:,m0]
 return np.stack([raw+fee,2*dot(d-e),2*dot(d-f),ch[:,:,1]-ch[:,:,0],l*0,fee,nr,u,l],axis=2).astype('f4')
def joint9(i,b):
 A=[];old=[];rp=[]
 for s,(a,tab,legal,d,o,new) in zip(observations(i,b),files(i,b)):
  n,h,w=s[1].shape;assert np.array_equal(s[0],a[:,:16])
  sel=tab[a[:,-1]];xx={};opt={}
  for t in range(sel.shape[1]):
   xx[t]=np.empty((n,16,9),'f4')
   for j in np.unique(sel[:,t]):
    q=sel[:,t]==j;ss=tuple(None if v is None else v[q]for v in s)
    xx[t][q]=stage9(ss,int(j))
  for j,k in ([(0,1),(5,2)]if b else [(3,1)]):opt[j,k]=stage9(s,basis(b,h,w,j))
  # Match the original DCT fallback in the primary test; add all 16 DCT paths to BOTH sides as an independent control.
  aux=stage9(s,0)
  A.append(a)
  for mode,f in [(False,old),(True,rp)]:
   z=records(a,d,tab,xx,opt,b,range(sel.shape[1]),mode)
   Q=np.zeros((n,16,14));Q[:,:,:9]=aux;Q[:,:,9]=-1;Q[:,:,10]=np.arange(16)%4;Q[:,:,11]=np.arange(16)//4
   f.append(np.concatenate([z,Q],1))
 return tuple(map(np.concatenate,(A,old,rp)))
def single(i):
 z=[]
 for b in [0,1]:
  h,x,p=aligned(i,b);a,y,r=joint9(i,b);assert np.array_equal(h,a)
  for name,t,u in [('primary',x,p),('adaptive',y,r),('union',np.concatenate([x,y],1),np.concatenate([p,r],1))]:
   s=trim(t,u,b,'active')
   for modelname in ['raw','charge','local','post']:
    inc={}
    for tag in ['A','B0','Cg','D0','D1','E']:
     op,typ,kind=profiles[tag];arr=t if op=='old'else s
     inc[tag]=pick0(arr,award(arr,b,typ,kind),modelname)
    for j,k in [('B0','A'),('D0','A'),('D0','Cg'),('Cg','A'),('D1','A'),('E','A')]:
     q=delta(inc[k],inc[j]);col=['raw','local','post','charge'].index(modelname)
     fr=h[:,0];fb,I=frameinfo(i);f=I[fr]
     z.append(dict(i=i,b=b,pool=name,tag=j+'-'+k,measure=modelname,value=pct(i,q[:,col].sum()),Is=100*q[f,col].sum()/fb[I].sum(),Bs=100*q[~f,col].sum()/fb[~I].sum(),post=pct(i,(q[:,2]+q[:,3]-q[:,0]if modelname=='charge'else q[:,2]).sum())))
 print(i,flush=True)
 return z
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:r=sum(ex.map(single,ids()),[])
 z=combine(r,['pool','tag','measure'],5);write('sensitivity',z)
 s=average(z,'sensitivity_mean',['pool','tag','measure'],['value','Is','Bs','post'])
 for t in s:
  if t['split']=='eval' and t['tag']in ['D0-A','D0-Cg']:print(t['pool'],t['tag'],t['measure'],np.round([t[k]for k in ['value','Is','Bs','post']],5))
