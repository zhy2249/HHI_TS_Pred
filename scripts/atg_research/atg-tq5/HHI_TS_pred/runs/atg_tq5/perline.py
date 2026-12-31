from carriers import *
from sift import joint
def collect(k):
 d=wdir(k,3)
 rec=wdir(k,0)/'rec.yuv'
 img=plane(k,rec);pre=np.fromfile(d/'db.i16','<i2').reshape(img.shape)
 with tempfile.TemporaryDirectory(dir=d)as scratch:
    scratch=P(scratch);(pre-img).astype('<i2').tofile(scratch/'errorplane.i16')
    codec.decoded(V/'field/Analyse',d/'stream.bin',scratch,case(k)['hashes'],'check',scratch/'rec.yuv')
    assert sha(scratch/'rec.yuv')==sha(rec)
    keys=np.fromfile(scratch/'ids.bin','<i4').reshape(-1,6)
    check=[(*h[:5],h[6]) for h,q in word(k)]
    assert np.array_equal(keys,check)
    synced(d/'removed.bin',(scratch/'errors.bin').read_bytes())
def source(k):
 a=events(k,True);v=np.fromfile(wdir(k,3)/'removed.bin','<i4')
 d=np.r_[0,np.cumsum([h[3]*h[4]for h,y in word(k)])]
 assert len(v)==d[-1]
 a['rem']=v[d[a['bid']]+a['r']]*np.sign(a['q'])/a['step']
 return a
def lab(keys):
 a=[source(k)for k in keys];x={t:np.concatenate([q[t]for q in a])for t in a[0]};n=x['case']=np.concatenate([np.full(len(q['lev']),i)for i,q in enumerate(a)])
 w=x['weight']*100/np.array([load(wdir(k,3)/'meta.json')['bits']for k in keys])[n]
 y=x['delta'];d=x['rem'];p=x['gj3']/512;o=x['O'];e=x['j']==x['L'];l=np.minimum(x['lev']-1,4);r=x['graw']/512;H=x['j']>=4
 A=dict(i=np.ones_like(y),d=d,p=p,O=o,L=l,h=H*1.,t=e*1.,g=r,c=p-r,w=x['gw1']/512,u=np.maximum(x['sraw'],0)/512,pd=p*d,ld=d*l,od=d*o,j=(x['j']==0)*1.,low=(l==0)*1.,sd=d*(x['st']&1),a1=x['st']&1)
 results=[]
 for sp in ['d','i d','i d p','i d g','i d w','i d O','i d L','i d h O','i d p O','i d p O L h','i d p O L h g','i d p O L h pd od ld','i d p O L h pd od ld u a1 sd j','i d p pd','i d O od']:
    X=np.stack([A[c]for c in sp.split()],1)
    C=[X[n==i].T@(X[n==i]*w[n==i,None]) for i in range(len(keys))]
    b=[X[n==i].T@(y[n==i]*w[n==i]) for i in range(len(keys))]
    def fit(indices):
        return np.linalg.solve(sum(C[i]for i in indices)+np.eye(X.shape[1])*.001,sum(b[i]for i in indices))
    def loss(z,i):return float((2*b[i]-z@C[i])@z)
    z=fit(range(len(keys)))
    q=[loss(fit([k for k in range(len(keys))if k//2!=i//2]),i)for i in range(len(keys))]
    s=[loss(z,i)for i in range(len(keys))]
    print('%s %+.4f %+.4f '%(sp,st.mean(q),st.mean(s)),*[round(a,4)for a in q],np.round(z,3))
    results.append(dict(features=sp,cv=st.mean(q),train=st.mean(s),param=' '.join('%.5f'%u for u in z),**dict(zip(keys,q))))
 write(V/'perline.csv',results)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(collect,dev))
 lab(dev)
