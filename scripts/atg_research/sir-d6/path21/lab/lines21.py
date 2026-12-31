from twentyone import *
import numpy as np
def original():
 b=work18/'Wave18.bin';assert sha(b)==tab18('cards')[0]['hash']
 p=np.fromfile(b,'u1')
 offset=7168+2848+4608+7040+1584
 q=p[offset:offset+3072]
 vals=np.stack([q&15,q>>4],-1).reshape(48,4,2,16).astype(int)-5
 # 8*y - 2*j - 1 in {-7,-5,-3,-1,1,3,5,7}
 return vals[:,::-1].transpose(0,3,2,1).reshape(-1,8)
def intervals(Y,precision=4,slopebits=6,interceptbits=8,odd=True):
 P=2**precision
 coords=np.arange(-7,8,2,dtype=int) if odd else np.arange(8)
 slope=np.arange(-2**(slopebits-1),2**(slopebits-1),dtype=int)
 n=len(Y);K=len(slope)
 lo=np.full((n,K),-2**(interceptbits-1))
 hi=np.full_like(lo,2**(interceptbits-1)-1)
 for k,t in enumerate(coords):
  # decode with floor((A+xB)/P)+3
  L=(Y[:,k]-3)[:,None]*P-slope[None,:]*t
  lo=np.maximum(lo,np.where((Y[:,k]>-5)[:,None],L,lo))
  hi=np.minimum(hi,np.where((Y[:,k]<10)[:,None],L+P-1,hi))
 ok=(lo<=hi).any(1)
 idx=(hi-lo).argmax(1);seq=np.arange(n)
 A=((lo+hi)//2)[seq,idx];B=slope[idx]
 value=np.clip((A[:,None]+coords*B[:,None])//P+3,-5,10)
 assert np.array_equal(ok,(value==Y).all(1))
 return ok,A,B
def stats():
 Y=original();assert ((np.diff(Y,axis=1)>=0).all(1)|(np.diff(Y,axis=1)<=0).all(1)).all()
 rows=[]
 for odd in [True,False]:
  for n in range(2,8):
   for k in [0,1]:
    a=n+4+k;b=n+1+int(not odd)+k
    v,A,B=intervals(Y,n,b,a,odd)
    rows.append(dict(centered=int(odd),precision=n,intercept=a,slope=b,paired=a+b,cost=(a+b)*96,covered=v.sum(),miss=len(v)-v.sum(),Amin=A[v].min(),Amax=A[v].max(),Bmin=B[v].min(),Bmax=B[v].max()))
    if odd or not len(v[~v]):print(odd,n,a,b,len(v[~v]),min(A[v]),max(A[v]),min(B[v]),max(B[v]))
 save21('intervals',rows)
if __name__=='__main__':stats()
