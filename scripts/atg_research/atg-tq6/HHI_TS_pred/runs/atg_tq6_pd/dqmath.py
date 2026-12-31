from grid import *
from aggregate import label
import ctypes,subprocess,itertools
def lib():
 so=here/'trellis.so'
 if not so.exists()or so.stat().st_mtime<(here/'dq.cpp').stat().st_mtime:
    subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror','-fPIC','-shared','dq.cpp','-o',so],check=True)
 f=ctypes.CDLL(str(so)).evaluate
 f.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p];f.restype=None
 return f
solve=lib()
names=['flat','last','fixedL','fixedSupport']
def evaluate(X,scan,mask,d,limit):
 X=np.ascontiguousarray(X,float);scan=np.ascontiguousarray(scan,np.int32);mask=np.ascontiguousarray(mask,np.int32)
 d=np.ascontiguousarray(d,float);N=len(mask);assert X.shape==(8,N) and len(d)>2*limit
 out=np.zeros((4,8,8))
 solve(N,scan.ctypes.data,mask.ctypes.data,limit,d.ctypes.data,X.ctypes.data,out.ctypes.data)
 return out
def test_solver():
 rng=np.random.default_rng(628)
 n=5
 for k in range(10):
    X=rng.normal(0,6,(8,n));I=np.r_[0,rng.permutation(np.arange(1,n))];f=rng.integers(0,2,n);f[k%n]=1
    d=grid(16,49).astype(float)/20
    y=evaluate(X,I,f,d,3);oracle=np.full(y.shape,1.e60)
    for v in itertools.product(range(4),repeat=n):
        if not any(v):continue
        prior=max(np.flatnonzero(f[I]));L=max(np.flatnonzero(np.array(v)[I]));p=0;st=0;cost=np.zeros(8)
        for j in I[::-1]:
            a=v[j]
            r=(2+2*int(math.log2(a))) if a else 0
            cost+=(np.abs(X[:,j])-d[2*a-st%2 if a else 0])**2+r
            if a%2 and j:p^=1<<((j-1)%3)
            st=(587280912>>(8*st+4*(a&1)))&15
        for m,allowed in enumerate([True,True,prior==L,np.array_equal(f,np.array(v)>0)]):
            if allowed:oracle[m,:,p]=np.minimum(oracle[m,:,p],cost+(L if m==1 else 0))
    assert np.max(abs(y-oracle))<1e-8
 print('DQ recursion exhaustive test passed',flush=True)
def study(k):
 meta=label(k);rows=[]
 for num,(q,b,_,_)in enumerate(blocks(k)):
    if q[8] or q[12]:continue
    w,h=q[3:5];N=w*h;W=math.sqrt(lam0(q));to=lambda x:x.reshape(h,w).astype(float)
    p=to(b[:,1]);x=D((to(b[:,0])-p)/W)
    d=to(b[:,4]-b[:,5])/(16*W)
    banks=[('pair',d),('gradient',pc(p)/W)]
    aa=np.arange(8)[:,None]*math.pi/4;C=np.cos(aa);S=np.sin(aa)
    g0=grid(N,q[5]).astype(float)*math.sqrt(N)/(32*W)
    limit=1023
    assert g0[limit*2-3]>np.linalg.norm(x) or g0[limit*2-3]==g0[-1]
    mask=b[:,3]!=0;idx=scan(h,w)
    assert np.where(mask[idx])[0].max()==q[6]
    for tag,g in banks:
        if np.ptp(g)<1e-9:continue
        for case,v in [('true',g),('mirror',g[:,::-1])]:
            u=D(v);u[0]=0;u/=np.linalg.norm(u)
            i,co,si,t,sg=sweep(u)
            if si<=1.e-10:t=np.zeros_like(x);t[1 if i!=1 else w]=1
            a=x[i]*sg;r=x@t
            z=x[None,:]+((C-1)*r-S*a)*t
            z[:,i]=(sg*(a*C+r*S)).flatten()
            out=evaluate(z,idx,mask,g0,limit)
            for m,mat in enumerate(out):
                initial=mat[0].min();free=initial-mat.min();val=initial-mat.diagonal().min()
                one=lambda j:initial-min(mat[0,::2].min(),mat[j,1::2].min())
                assert val<=free+1.e-6 and np.isfinite(val)and val>-1e10
                rows.append(dict(num=num,tag=tag,phase=case,poc=q[0],area=N,ref=q[6],dct2=int(q[15]==q[16]==0 and not q[11]),model=names[m],base=initial,oracle=free,net=val,angle=int(np.argmin(mat.diagonal())),bin45=one(1),bin90=one(2),bin180=one(4)))
 write(here/'capture'/k/'trellis.csv',rows)
 print(k,'computed',len(rows),flush=True)
def summarize():
 out=[];frames=[]
 for k in paths:
    sc=100/label(k)['bits'];rows=csvread(here/'capture'/k/'trellis.csv')
    for tag,phase,mod in itertools.product(('pair','gradient'),('true','mirror'),names):
        r=[v for v in rows if v['tag']==tag and v['phase']==phase and v['model']==mod]
        for scope,f in [('all',r),('DCT2',[v for v in r if int(v['dct2'])]),('large',[v for v in r if int(v['area'])>=256]),('small',[v for v in r if int(v['area'])<256])]:
            gain=np.array([float(v['net'])for v in f]);sums=lambda key:sum(float(v[key])for v in f)*sc
            out.append(dict(**label(k),guide=tag,pop=scope,phase=phase,model=mod,n=len(f),wins=int((gain>1e-8).sum()),loss=int((gain<-1e-8).sum()),free=sums('oracle'),cost=sums('oracle')-sums('net'),net=sums('net'),bit45=sums('bin45'),bit90=sums('bin90'),bit180=sums('bin180')))
            if scope in ('all','DCT2'):
                for p in sorted({int(v['poc'])for v in f}):
                    z=[v for v in f if int(v['poc'])==p]
                    frames.append(dict(**label(k),guide=tag,pop=scope,phase=phase,model=mod,poc=p,n=len(z),net=sc*sum(float(v['net'])for v in z)))
 write('dq.csv',out);write('dq_frames.csv',frames)
 for r in out:
    if r['phase']=='true' and r['pop']=='all':
        print(r['title'][:3],r['frames'],r['guide'][:2],r['model'],*[round(r[k],5)for k in ['free','net','bit90']])
if __name__=='__main__':
 test_solver()
 if 'build'in sys.argv:
    with cf.ProcessPoolExecutor(3)as p:list(p.map(study,paths))
 summarize()
