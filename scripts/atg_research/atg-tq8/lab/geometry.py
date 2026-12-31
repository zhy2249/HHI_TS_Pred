"""Conditional pair of codewords. No encoding or decoding. Units: normalized bit equivalents."""
from records import *
def dot(a,b):return np.sum(a*b,axis=1)
def rr(z):return np.sign(z)*np.floor(np.abs(z)+.5)
def longlist(role):return [x['k']for x in read(Z/'long_pairs.csv')if x['set']==role]
def dem(k):
 if k in main():return bits(k)
 return int(next(x['bits']for x in read(Z/'long_pairs.csv')if x['k']==k))
def vectors(a,opt):
 m=(a[:,14:17]+a[:,17:20])*.5
 d=(a[:,14:17]-a[:,17:20])*.5
 v=d[:,[2,1,0]]*[-1,0,1]
 x=a[:,20:23]*(1-opt)+a[:,23:26]*opt
 e=x-m
 assert np.all(dot(d,v)==0)and np.all(dot(v,v)>0)
 return m,d,v,e
def assign(a,t):
 u=a[:,6].astype(int);c=(a[:,7]>0)*1;h=a[:,8].astype(int);i=a[:,2].astype(int)
 if t=='P':return u
 if t=='PC':return u*2+c
 if t=='PCI':return u*4+c*2+i
 if t=='PCH':return u*8+c*4+h
 if t=='PCHI':return u*16+c*8+h*2+i
 if t=='PH':return u*4+h
 if t=='PI':return u*2+i
 raise ValueError(t)
def optimum(g,h,c,A,B):
 # Dual to a choice of each observation's sign; a convex maximum is at a vertex of a zonotope.
 x=c*g/np.sqrt(A);y=c*h/np.sqrt(B)
 s=np.where((x>0)|((x==0)&(y>=0)),1,-1)
 X=s*x;Y=s*y;ii=np.argsort(np.arctan2(Y,X))
 sx=X.sum()-2*np.r_[0,np.cumsum(X[ii])];sy=Y.sum()-2*np.r_[0,np.cumsum(Y[ii])]
 j=(sx*sx+sy*sy).argmax()
 xx,yy=sx[j]/np.sqrt(A),sy[j]/np.sqrt(B)
 if xx<0:xx=-xx;yy=-yy
 assert np.isclose(A*xx*xx+B*yy*yy,np.dot(c,abs(g*xx+h*yy)),rtol=2e-7)
 return xx,yy
def fit(keys,tag,beta=.25):
 v=[];c=[]
 for k in keys:
    a=np.load(C/(k+'.npy'));v.append(a);c.append(a[:,10]*100/dem(k)/len(keys))
 a=np.vstack(v);c=np.hstack(c);idx=assign(a,tag);m,d,w,e=vectors(a,beta)
 g=dot(e,d);h=dot(e,w)
 A=dot(d,d);B=dot(w,w)
 rows=[]
 for j in range(max(idx)+1):
    b=idx==j
    if not b.any():rows.append([1,0,0,0,0]);continue
    u=c[b];D=u@A[b];E=u@B[b]
    r=float(u@abs(g[b])/D);xx,yy=optimum(g[b],h[b],u,D,E)
    v0=(u@abs(g[b]))*2-D
    rows.append([xx,yy,int(b.sum()),D*(r-1)**2,xx*xx*D+yy*yy*E-v0])
 return np.array(rows)
def getcoef(w,arm):
 x=w[:,0].copy();y=w[:,1].copy()
 if arm=='real':return x,y
 if arm=='angle':
    # contrast-plane coefficients, Euclidean normalization here is on the parameters
    q=(x*x+y*y)**.5;x=x/q;y=y/q
 elif arm=='axial':y=y*0
 elif arm=='turn':x=x*0+1
 elif arm=='swap':x=x*0+1;y=y*0
 elif arm!='mix':raise ValueError(arm)
 return np.clip(np.rint((x-1)*16),-4,4)/16+1,np.clip(np.rint(y*16),-4,4)/16
def paired(a,W,tag,arm):
 j=assign(a,tag);x,y=getcoef(W,arm);m,d,v,e=vectors(a,0)
 dd=(x[j,None]-1)*d+y[j,None]*v
 # symmetric step in integer units so the center remains exact
 if arm!='real':dd=rr(dd)
 new=d+dd
 if arm!='real':
    for b in [m+new,m-new]:assert (b==np.rint(b)).all()and np.max(abs(b))<=32767
 return new
def compare(a,p,beta=0):
 m,d,v,e=vectors(a,beta);c=a[:,10];s=a[:,9]
 k=c*(dot(d,d)-dot(p,p));lo=2*c*dot(e,d);hi=2*c*dot(e,p)
 return k,lo,hi,s
def saved(v,gap):
 k,low,high,s=v
 return k+abs(high-gap/2)-abs(low-gap/2)
def inter(v,r):
 k,lo,hi,s=v
 a=saved(v,-r);b=saved(v,r)
 c=saved(v,np.clip(2*lo,-r,r));d=saved(v,np.clip(2*hi,-r,r))
 return np.minimum.reduce([a,b,c,d]),np.maximum.reduce([a,b,c,d])
def assess(k,a,U,tag,arm,scope='all'):
 if scope=='active':a=a[a[:,6]==1]
 if scope=='pulse':a=a[a[:,6]==0]
 p=paired(a,U,tag,arm)
 v=compare(a,p);l,h=inter(v,1)
 b,x,y,s=v
 old=m0=vectors(a,0)[1];w=a[:,10];B=dem(k)
 r=lambda z:100*float(np.sum(z))/B
 g=saved(v,0);fix=b+s*(y-x);prev=abs(x)-s*x
 opt=saved(compare(a,p,1),0)
 assert np.allclose(g,fix+np.abs(y)-s*y-prev)
 return dict(k=k,tag=tag,arm=arm,scope=scope,bits=B,events=len(a),blocks=len(np.unique(a[:,0])),changed=int(np.count_nonzero(np.any(p!=old,axis=1))),gain=r(g),late=r(opt),fixed=r(fix),past=r(prev),flag=r(s*y<0),switched=int(sum(x*y<0)),first=r(g[a[:,1]==0]),other=r(g[a[:,1]!=0]),positive=r(np.maximum(g,0)),negative=r(np.minimum(g,0)),lo1=r(l),hi1=r(h),aligned1=r(saved(v,-s)),aligned2=r(saved(v,-2*s)),header=r(g)-2400/B)
def run():
 tags=['P','PC','PCI','PCH','PCHI','PH','PI']
 keys=longlist('learn');sel=longlist('select')
 W={name:fit(keys,name)for name in tags}
 write('coeff', [dict(name=t,group=i,alpha=a,beta=b,count=int(n),radial=r,both=c)for t,w in W.items()for i,(a,b,n,r,c)in enumerate(w)])
 rows=[]
 for k in sel:
    a=np.load(C/(k+'.npy'))
    for tag in tags:
        for arm in ['real','mix','axial','turn','angle']:
            rows.append(assess(k,a,W[tag],tag,arm))
 write('selection',rows)
 for t in tags:
    for r in ['real','mix','axial','turn','angle']:
        p=[z for z in rows if z['arm']==r and z['tag']==t]
        print(t,r,np.round([np.mean([x[a]for x in p])for a in ['gain','late','fixed','past','lo1','aligned1','header']],5))
 np.savez(out/'fit.npz',**W)
if __name__=='__main__':run()
