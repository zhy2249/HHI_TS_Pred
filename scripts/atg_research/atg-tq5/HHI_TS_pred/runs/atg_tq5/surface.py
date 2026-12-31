from perline import *
def full(k):
 src=V/'tables'/f'full_{k}.npz'
 if src.exists():return dict(np.load(src))
 x=events(k);a,b=(np.fromfile(wdir(k,g)/'sig.bin','<i4').reshape(-1,15)for g in (2,3))
 sel=list(range(11))+[12];assert np.array_equal(a[:,sel],b[:,sel])
 seq=list(word(k));h=np.array([z for z,_ in seq]);ix=np.r_[0,np.cumsum(h[:,3]*h[:,4])]
 base=np.concatenate([w for _,w in seq]);q=base[:,3];ids=np.repeat(np.arange(len(h)),np.diff(ix));pos=np.arange(len(q))-ix[ids]
 j=np.empty_like(pos);j[base[:,6]+ix[ids]]=pos
 idx={tuple(u[:3]):i for i,u in enumerate(h)}
 v=np.array([idx.get(tuple(t),-1)for t in a[:,:3]])
 ok=v>=0;v=v[ok];a=a[ok];b=b[ok]
 i=ix[v]+a[:,7];assert np.all(j[i]==a[:,6])and np.all((q[i]!=0)==a[:,12])
 assert len(np.unique(i))==len(i)
 col={}
 for t in ('raw','w1','j3'):
    p=np.full(len(q),-1);p[i]=(a[:,10]if t=='raw'else(a if t=='w1'else b)[:,11])
    g=np.full(len(q),-1);gi=ix[x['bid']]+x['r']
    assert np.all(p[gi]==x['s'+t]);g[gi]=x['g'+t]
    col['s'+t]=p;col['g'+t]=g
 M=np.full(len(q),-1);O=M.copy();M[i]=b[:,13];O[i]=b[:,14];O[gi]=x['O'];M[gi]=x['M']
 step=np.zeros(len(h));step[x['bid']]=x['step'];assert min(step)>0
 weight=np.zeros(len(h));weight[x['bid']]=x['weight']/x['step']**2
 d=np.fromfile(wdir(k,3)/'removed.bin','<i4')
 e=np.fromfile(wdir(k,3)/'errors.bin','<i4')
 assert len(d)==len(e)==len(q)
 out=dict(d=d,e=e,idx=ids,j=j,q=q,L=h[ids,6],M=M,O=O,step=step[ids],w=weight[ids],**col)
 np.savez(src,**out)
 return out
def cells(k):
 x=full(k);flag=(x['q']!=0)*1;D=x['d'].astype(float);y=x['e'];w=x['w']*100/load(wdir(k,3)/'meta.json')['bits']
 mask=(x['j']<=x['L']);c=(x['sraw']>=0)
 for t in ('raw','w1','j3'):
    g=x['g'+t];s=x['s'+t]
    for name,S in [('s',s),('gt',g),('pair',np.where(flag,g,s))]:
        col=S//128+1
        yield (name+t,10*flag+col,w*D*y,w*D*D,len(flag))
    z=np.where(c,flag-(s+.5)/512.,0)
    yield (t+'innov', np.where(c,np.clip(np.floor(z*4),-4,3).astype(int)+5,flag*10), w*D*y,w*D*D,len(flag))
 for name,col in [('support',flag*10),('tail',flag*10+mask),('signaled',flag*10+c),('occupancy',flag*10+x['O']+1),('level',np.minimum(np.abs(x['q']),5)),('plain',flag*0)]:
    yield name,col,w*D*y,w*D*D,len(flag)
def diagnose(keys):
 rows=[];comparisons=[]
 for k in keys:
    for name,label,g,h,N in cells(k):
        z=np.bincount(label,g,minlength=19);r=np.bincount(label,h,minlength=19);n=np.bincount(label,minlength=19)
        for j in np.where(n>0)[0]:rows.append(dict(key=k,label=name,bucket=j,n=n[j],g=z[j],h=r[j],slope=z[j]/max(1.e-10,r[j]),value=z[j]**2/max(1.e-10,r[j])))
 write(V/'bins.csv',rows)
 for tag in dict.fromkeys(t['label']for t in rows):
    H=np.zeros((4,20));G=H.copy()
    for v in rows:
        if v['label']==tag:
            i=keys.index(v['key']);j=v['bucket'];H[i,j]=v['h'];G[i,j]=v['g']
    real=G.sum(0)/(H.sum(0)+.001)
    cv=np.zeros(4)
    for f in [0,1]:
        test=np.arange(4)//2==f
        x=G[~test].sum(0)/(H[~test].sum(0)+.001)
        cv[test]=(2*G[test]@x)-H[test]@(x*x)
    total=(G.sum(0)*real).sum()/4
    print(tag,'%.4f %.4f'%(cv.mean(),total),' '.join('%s:%+.2f'%(j,real[j])for j in np.where(H.sum(0)>0)[0]))
    comparisons.append(dict(feature=tag,cv=cv.mean(),allfit=total,**dict(zip(keys,cv))))
 write(V/'coarse.csv',comparisons)
if __name__=='__main__':diagnose(dev)
