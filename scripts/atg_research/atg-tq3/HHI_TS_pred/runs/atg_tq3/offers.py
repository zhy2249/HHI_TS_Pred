from measured import *
from rays import family,fwd
import math
def compare(k,final=True):
    results=[];joint=[]
    for idx,h,t,lam,c in match(k,final):
        p,x,y,w,l,qp,L,nz,intra=h[:9];n=l*w
        r0=t[:,2].astype(float);err=t[:,0]-np.clip(t[:,1]+t[:,2],0,1023)
        A=np.stack([fwd(a).ravel()for a in family(t[:,1].reshape(l,w))],axis=1);A[0]=0
        fe=fwd(err.reshape(l,w)).ravel()
        fq=t[:,3];rx=t[:,4];src=t[:,5];G=np.array(A);hi=t[:,6]
        scale=.57*np.exp2((qp-12.)/3.)/lam
        proj=lambda v,u:(v@u)**2/np.maximum((u*u).sum(axis=0),1e-9)
        op=[np.ones(n),fq==0,np.abs(fq)==1,np.abs(fq)>0]
        for j,M in enumerate(op):
            F=A*M[:,None]
            sub,s,_=np.linalg.svd(F,full_matrices=False)
            sub=sub[:,s>1e-7];oracle=np.sum((fe@sub)**2)/lam
            a1=proj(fe,F)/lam
            r=(fe@F)/np.sqrt(np.maximum((F*F).sum(axis=0),1e-9)*lam)
            v=rx/np.sqrt(lam)*2**(-(5-(int(np.log2(n))//2))+.5*(int(np.log2(n))%2))
            obs=(t[:,3]!=0)&(np.arange(n)>0);z=v@(A*obs[:,None])
            per=(z*(F*F).sum(0)**.5/np.maximum((A*A).sum(0),1e-9))*r
            results.append([j,p,intra,w*l,nz,L,oracle,max(a1),*a1,*(abs(r)>2.0),*r,*per])
        qv=t[:,3];M=(qv==0);alpha=2**(-(5-(int(np.log2(n))//2))+.5*(int(np.log2(n))%2))
        # projection of the available reconstruction into the same subspace
        A0=A*(~M)[:,None];A1=A*M[:,None]
        cov=A1@np.linalg.pinv(A.T@A,rcond=1e-8)@(A0.T@(rx*alpha))
        vals=[fe@cov/lam, cov@cov/lam]
        for f,y in zip(A0.T,A1.T):
            u=(f@(rx*alpha))/(f@f+y@y+1.e-9)*y
            vals.extend([fe@u/lam,u@u/lam])
        joint.append(vals)
    z=np.array(results);v=np.array(joint);bits=int(cat[k]['bits'])
    print(k,len(v),'bits',bits)
    for j in [0,1,2,3]:
      a=z[z[:,0]==j]
      print(j,'span,top',np.round(a[:,6:8].sum(0)*100/bits,3),'single',np.round(a[:,8:13].sum(0)*100/bits,3),'net>5',round(float(100*np.maximum(0,a[:,7]-5).sum()/bits),3))
    u=v[:,0::2].sum(0);f=v[:,1::2].sum(0);print('from visible',np.round(u/np.maximum(1,f),3),np.round(u*u/np.maximum(1,f)*100/bits,4))
    np.save(R/'rays'/(k+'-offers.npy'),z)
if __name__=='__main__':
 for k in keys:compare(k)
