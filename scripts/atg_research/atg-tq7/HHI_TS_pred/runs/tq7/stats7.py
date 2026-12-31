from bank7 import *
import itertools
def byshape(k):
 b0=collections.defaultdict(list)
 for q,b in block7(k):b0[q[4],q[3]].append((q,b))
 for (H,W),m in b0.items():
    a=np.array([x[0] for x in m],np.int32);u=np.stack([x[1][:,:4]for x in m],0).reshape(-1,H,W,4)
    scale=np.sqrt(.57*2.**((a[:,7]+.25)/3))[:,None,None]
    yield a,u,scale
def neighbour(v,i,j):
 h,w=v.shape[-2:]
 return v[:,np.clip(np.arange(h)+i,0,h-1)[:,None],np.clip(np.arange(w)+j,0,w-1)[None,:]]
dirs=[[(0,1),(0,-1),(-1,0),(1,0)],[(1,1),(-1,-1),(1,-1),(-1,1)],[(0,2),(-2,0),(0,-2),(2,0)]]
def kern(v,radius=0):
 d=np.stack([neighbour(v,i,j)-v for i,j in dirs[radius]],0)
 s=0*d[0]
 return [np.mean(d,axis=0)]+[np.mean(np.clip(d,-t,t),axis=0)for t in [.125,.25,.5,1,2]]
def regress(a,u,sd):
 orig,pred,res,q=[z.astype(float)for z in u.transpose(3,0,1,2)]
 r=res/sd;p=pred/sd;z=r+p
 err=(orig-pred-res)/sd
 d={'r':r,'DC':np.broadcast_to(r.mean((1,2),keepdims=True),r.shape),
    'cs':np.clip(r,-1,1)}
 for name,v in [('r',r),('z',z),('p',p)]:
    for i,t in enumerate(kern(v)):d[name+str(i)]=t
 for name,v in [('r',r),('z',z)]:
    for j in (1,2):
        for i,t in enumerate(kern(v,j)):
            if i in [0,3,5]:d[name+str(j)+'x'+str(i)]=t
 b=tuple(d);v=np.stack(list(d.values()),3).reshape(-1,len(d))
 return b,v,err.ravel()
def train(k):
 out=collections.defaultdict(lambda:0);m=rawinfo(k)
 for a,u,s in byshape(k):
    H,W=u.shape[1:3];N=H*W
    for start in range(0,len(a),max(1,100000//N)):
        z=slice(start,start+max(1,100000//N));nm,x,e=regress(a[z],u[z],s[z])
        rows=a[z];target=(rows[:,8]*1).repeat(N);nz=(np.count_nonzero(u[z,:,:,3],(1,2)))
        for j in [0,1]:
            I=np.where(target==j)[0]
            if not len(I):continue
            v=x[I];t=e[I];pre=str(j)
            out[pre+'r']+=v.T@v
            out[pre+'e']+=v.T@t;out[pre+'n']+=len(I);out[pre+'s']+=t@t
 for v in list(out):out[v]=out[v]/m['bits']*100
 path=cd(k)/'reg.npz';np.savez(path,labels=nm,**out)
 print(k,'ready',flush=True)
def show():
 data={k:dict(np.load(cd(k)/'reg.npz'))for k in learn+dev7}
 b=list(data[learn[0]]['labels']);print('fields',b)
 for j in '10':
    t=sum(data[k][j+'r']for k in learn);u=sum(data[k][j+'e']for k in learn)
    for i,G in enumerate([['r'],['DC','r'],['r','DC','cs'],['r0'],['p0'],['z0'],['r3'],['z3'],['r','DC','r0','r3'],[n for n in b if n.startswith('r')or n in ('DC','cs')],b]):
        ids=[b.index(x)for x in G];v=np.zeros_like(u);v[ids]=np.linalg.solve(t[ids][:,ids]+np.eye(len(ids))*.001,u[ids])
        vals=[v@(2*d[j+'e']-d[j+'r']@v)for d in data.values()]
        print(j,i,*(round(z,4)for z in (np.mean(vals[:len(learn)]),np.mean(vals[len(learn):]),*vals[len(learn):])),v[ids].round(4)if i<9 else'')
    print('marginal',[(k,round(float(data[k][j+'s']),2))for k in dev7])
if __name__=='__main__':
 if 'train'in sys.argv:
    with cf.ProcessPoolExecutor(5)as p:list(p.map(train,learn+dev7))
 show()
