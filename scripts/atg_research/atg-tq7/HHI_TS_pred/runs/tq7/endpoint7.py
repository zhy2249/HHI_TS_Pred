from bank7 import *
def sample(k):
 x=np.load(cd(k)/'slopes.npy');b=x[x[:,8]==0];r=b[:,0];W=b[:,14];H=b[:,15];I=b[:,19];Q=b[:,18]
 assert np.array_equal(b[:,1],b[:,17])
 return dict(X=r%W,Y=r//W,W=W,H=H,I=I,Q=Q,B=b[:,23],bits=rawinfo(k)['bits'])
def entropy(t):
 t=t[t>0];return 0 if not len(t)else t.sum()*np.log2(t.sum())-t@np.log2(t)
def diag(k):
 d=sample(k);v=np.zeros(6);c=d['X']+d['Y']*d['W']
 for W in [4,8,16,32]:
    for H in [4,8,16,32]:
        r=(d['W']==W)&(d['H']==H)
        a=np.bincount(c[r],minlength=W*H).reshape(H,W)
        if a.sum()==0:continue
        h=entropy(a);x=entropy(a.sum(0));y=entropy(a.sum(1));p=entropy(np.sort(a,axis=1).sum(0));q=entropy(np.sort(a,axis=0).sum(1))
        joint=sum(entropy(np.bincount(c[r&(d['I']==i)],minlength=W*H))for i in [0,1])
        v+=np.array([x+y,x+y-h,x-p,y-q,x+y-joint,a.sum()])
 return v/d['bits']*100
def counts(k):
 z=sample(k)
 return {(w,h):np.bincount((z['X']+z['Y']*w)[(z['W']==w)&(z['H']==h)],minlength=w*h).reshape(h,w)for w in (4,8,16,32)for h in (4,8,16,32)}
if __name__=='__main__':
 for k in learn+dev7:print(k,np.round(diag(k),3))
 for p in [4,8]:
    print(p,sum(counts(k)[p,p]for k in learn))
