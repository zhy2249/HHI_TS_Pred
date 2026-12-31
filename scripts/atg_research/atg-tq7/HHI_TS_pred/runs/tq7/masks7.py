from orient7 import *
def pre(k):
 a=np.load(cd(k)/'signs.npz')['a'];z=archive.get_sign(cd(k))
 rows=[];cost=[];h0=0;zz=[];pos=[];gu=[]
 for h,q in block7(k):
    if h[:5] not in z:continue
    p,c=z[h[:5]];l=len(p);assert l==a[h0,5] and tuple(a[h0,:5])==h[:5]
    levels=abs(q[p,3]);assert sum(levels>1)==a[h0,10];h0+=1
    rows.append(np.pad(levels,(0,4-l)))
    pos.append(np.pad((p%h[3])*(32//h[3])+(p//h[3])*(32//h[4]),(0,4-l)))
    zz.append(np.pad(p,(0,4-l)))
    cost.append(np.pad(c,(0,16-len(c)),constant_values=10000000))
 L=np.array(rows);C=np.array(cost);m=a[:,5];vec=a[:,11]
 U=np.zeros((len(m),5,4),'i4')
 for u in range(1,5):
    p=np.where(m==u)[0]
    if not len(p):continue
    for t in range(1,u+1):
        q=np.arange(1<<u);mask=(1<<(u-t))-1
        v=np.where(((q^vec[p,None])&mask)==0,C[p,:1<<u],9999999)
        for j in range(t):
            h=u-1-j
            h0=v.argmin(1)
            U[p,t,j]=((h0^vec[p])>>h)&1
            v[((q^vec[p,None])>>h)>0]=9999999
 assert np.array_equal(np.sum(U[np.arange(len(a)),m]*(1<<np.maximum(0,m[:,None]-1-np.arange(4))),1),residual(a,C))
 np.savez(cd(k)/'mask.npz',a=a,l=L,c=C,u=U,x=np.array(pos),p=np.array(zz))
 print(k,len(m),flush=True)
def loadset(keys):
 data=[dict(np.load(cd(k)/'mask.npz'))for k in keys]
 return {n:np.vstack([row[n]for row in data])for n in data[0]},np.concatenate([np.full(len(row['a']),100/rawinfo(k)['bits']/len(keys))for row,k in zip(data,keys)])
def get(ds):
 x,w=ds;a=x['a'];l=x['l'];pos=x['x'];u=x['u'];m=a[:,5];gx=a[:,10];H=a[:,8]
 idx=np.arange(len(a));r=u[idx,m,:]
 return m,gx,H,l,pos,u,r,w
def report(keys):
 m,gx,H,l,pos,u,r,w=get(loadset(keys))
 for c in [0,1]:
    for ma in ['all','large','small','unit','DC','lo','hi','first','rest']:
        fl={'all':l>0,'large':l>=4,'small':(l==2)|(l==3),'unit':l==1,'DC':pos==0,'lo':(pos<=6)&(pos>0),'hi':pos>6,'first':np.arange(4)==0,'rest':np.arange(4)!=0}[ma]
        sel=(H[:,None]==c)&fl&(l>0)
        print(c,ma,'density %.3f p %.4f'%(np.sum(w[:,None]*sel),np.sum(w[:,None]*r*sel)/np.sum(w[:,None]*sel)))
if __name__=='__main__':
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(5)as pool:list(pool.map(pre,learn+dev7))
 report(learn)
