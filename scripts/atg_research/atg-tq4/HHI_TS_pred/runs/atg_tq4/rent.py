from profile import *
def evaluate(k):
 x,z=data(k);_,opt,o=matrix(x);b=o[:,0];bits=int(cat[k]['bits'])
 S=lambda a:np.round(a.sum(axis=0)*100/bits,3)
 print(k)
 for p in [.5,.25,.125,.0625,.03125,.015625]:
    J=np.minimum(b[:,None]-np.log2(1-p),o-np.log2(p))
    print(p,S(b[:,None]-J)[1:5],(b[:,None]-np.log2(1-p)>o-np.log2(p)).sum(0)[1:5])
 for m in [1,3]:
    for field,x1 in [('K',x[:,13]),('last',x[:,12]+1),('L1',x[:,17])]:
       best=[];prefix=np.minimum
       for sc in [1,2,4]:
         fee=np.log2(1+(x1/(8*sc))**2)
         if sc==4:fee=np.minimum(fee,1.0)
         fee=np.minimum(fee,.75);p=1-2**(-fee)
         val=x[:,14]+x[:,16]/x[:,15]+np.where(x[:,11]==0,fee,-np.log2(p))
         val[~np.isin(x[:,11],[0,m])]=1.e10
         a=np.full(len(b),1.e9)
         np.minimum.at(a,x[:,0].astype(int)-1,val)
         best.append(S(b-a))
       print(m,field,best)
if __name__=='__main__':
 for k in keys:evaluate(k)
