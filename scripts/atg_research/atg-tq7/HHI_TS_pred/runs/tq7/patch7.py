from sub7 import *
from stats7 import neighbour,dirs
def inputs(k,quick=False):
 d=cd(k);gg=collections.defaultdict(list)
 unit=np.fromfile(d/'unit.i16','<i2')
 idx=0
 if quick:
    e=np.zeros_like(unit);b=np.zeros(len(e),dtype=int)
    def iterator():
        for aa,qq in block7(k):
            qp=min(55,max(0,aa[7]));t=min(48,max(1,(([16,18,20,23,25,29][qp%6]<<(qp//6))+32)>>6))
            yield aa,qq,t,None,np.zeros(len(qq),dtype=int)
 else:
    r=np.load(d/"rdo.npz");e=r["e"];b=r["B"];iterator=lambda:values(k)
 for j,(a,q,t,_,ee) in enumerate(iterator()):
    n=len(q);gg[a[4],a[3]].append((a+(int(t),int(b[j]),idx),np.column_stack((q[:,1:4],unit[idx:idx+n],e[idx:idx+n],ee))))
    idx+=n
 assert idx==len(e)==len(unit)
 x=np.zeros((idx,64),dtype='i1');y=np.zeros((idx,7),dtype='f4')
 for (H,W),v in gg.items():
    n=H*W;step=max(1,140000//n)
    for l in range(0,len(v),step):
        z=v[l:l+step];a=np.array([p[0]for p in z],np.int32);u=np.stack([p[1]for p in z],0).reshape(-1,H,W,6)
        ix=a[:,28,None]+np.arange(n);ix=ix.ravel()
        p,r,q,o,e0,e1=u.transpose(3,0,1,2);zz=p+r
        t=a[:,26,None,None];I=a[:,8,None,None];B=a[:,27,None,None];Q=a[:,7,None,None]
        count=(q!=0).sum((1,2))[:,None,None]
        cnt=(abs(q)==1).sum((1,2))[:,None,None]
        def norm(m,scale=16):
            return np.clip(np.sign(m)*((abs(m)*scale+t//2)//t),-127,127)
        def group(g):
            for dx,dy in g:
                yield neighbour(zz,dy,dx)-zz,neighbour(r,dy,dx)-r,neighbour(o,dy,dx)-o
        # 0..2 levels. 3..26 eight oriented contrasts. 27..42 BIF-shaped basis.
        xs=[norm(r,8),norm(o),norm(r-o,8)]
        di=[z for g in dirs for z in group(g)]
        for f0 in di[:8]:xs.extend([norm(t0)for t0 in f0])
        for m in [1,3]:
            for a0,d0,e2 in di[:8]:
                xs.append(norm(2*np.clip(a0,-m*t,m*t)-np.clip(a0,-2*m*t,2*m*t),32//m))
        for f0 in di[8:]:xs.extend([norm(t0)for t0 in f0[:2]])
        # 51.. metadata
        xs+=[32*I,32*B,4*(Q-32),32*cnt//count,128*count//n,32*(n>=128),32*(a[:,16,None,None]>0),32*(a[:,15,None,None]>0),32*(a[:,6,None,None]==0),np.minimum(64,512*count//n),32*(W==4),32*(H==4),32*int(H==W)]
        assert len(xs)==64
        for j,f0 in enumerate(xs):x[ix,j]=np.clip(np.broadcast_to(f0,r.shape).ravel(),-127,127)
        for j,v0 in enumerate([e0,e1,t,Q,I,B,a[:,0,None,None]]):y[ix,j]=np.broadcast_to(v0,r.shape).ravel()
 np.save(d/'x.npy',x);np.save(d/'y.npy',y)
 print('inputs',k,len(x),flush=True)
def xy(k):
 d=cd(k);return np.load(d/'x.npy',mmap_mode='r'),np.load(d/'y.npy')
if __name__=='__main__':
 with cf.ProcessPoolExecutor(4)as pool:list(pool.map(inputs,learn+dev7+test))
