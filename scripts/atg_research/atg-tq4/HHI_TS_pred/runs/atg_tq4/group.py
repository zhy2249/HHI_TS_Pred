from profile import *
def work(x,z,per=128):
 key=np.stack([z[:,1],z[:,2]//per,z[:,3]//per],axis=1)
 p,idx=np.unique(key,axis=0,return_inverse=True)
 return idx
def mat(x,mode,fee):
    J=x[:,14]+x[:,16]/x[:,15]
    share=np.isscalar(fee)
    vals=np.where(x[:,11]>0,fee if share else fee[:,1],0 if share else fee[:,0])
    a=np.full((int(x[:,0].max()),2),np.inf)
    f=(x[:,11]==0)|(x[:,11]==mode)
    np.minimum.at(a,(x[f,0].astype(int)-1,(x[f,11]!=0).astype(int)),J[f]+vals[f])
    return a
def aid(x,z):
 b=mat(x,1,0)[:,0];idx=work(x,z);m=int(idx.max()+1)
 agg=lambda f:np.bincount(idx,f)
 rho=z[:,15]/np.exp2((z[:,6]-3.)/3.-2);rho=agg(rho)/agg(rho**0)
 return b,idx,rho,agg
def inspect(k):
 x,z=data(k);b,ids,rho,agg=aid(x,z);B=int(cat[k]['bits']);P=lambda x:np.round(100*x/B,3)
 print(k,'groups',len(rho),'nLow',sum(rho<.26))
 for idx in [1,2,3,4]:
    a=mat(x,idx,0)
    answers=[agg(b-a[:,1])]
    for kind in ['constant','conditional']:
       fee=np.ones((len(x),2))
       if kind=='conditional':
          p=x[:,13]**2/(x[:,13]**2+16**2)
          p=np.minimum(.5,p);fee[:,0]=-np.log2(1-p);fee[:,1]=-np.log2(p)
       v=agg(b-mat(x,idx,fee).min(1));answers.append(v)
    for name,arr in zip(['one','union','sparse'],answers):
        a1=arr[rho<.26].sum();a2=arr[rho>=.26].sum()
        print(idx,name,P(np.array([a1,a2,np.maximum(arr-1,0).sum()-len(arr)])),round(float(arr.max()),1))
if __name__=='__main__':
 for k in keys:inspect(k)
