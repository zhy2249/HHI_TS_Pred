from tiles7 import *
@lru_cache(None)
def pack(k):
 a=read(k);w,h=a[:,2],a[:,3];offset=np.cumsum(w+h)-w-h
 p=np.fromfile(cd(k)/'tariff.bin','u4').astype('f4')/32768
 assert len(p)==np.sum(w+h)
 return a,p,offset,w,h,rawinfo(k)['bits']
def terms(ks):
 P0={};sets=[]
 for k in ks:
    a,p,o,w,h,b=pack(k);sel=(w>=4)&(h>=4)&(w<=32)&(h<=32)
    # equal-weight each point, avoid high leverage from few high-QP TUs
    idx=np.where(sel)[0];zz=a[idx];X=np.zeros((len(zz),32),'f4');Y=X.copy()
    for W in [4,8,16,32]:
        i=np.flatnonzero(w[idx]==W)
        X[i,:W]=p[o[idx[i],None]+np.arange(W)]
        i=np.flatnonzero(h[idx]==W)
        Y[i,:W]=p[o[idx[i],None]+w[idx[i],None]+np.arange(W)]
    sets.append((zz,X,Y,np.full(len(zz),500000/b),np.full(len(zz),len(sets))))
 return [np.concatenate(v)for v in zip(*sets)]
def prices(dataset,tags):
 a,X,Y,w,ix=dataset;label=code(a,tags,1);order=label.argsort();g=label[order];groups=np.split(order,np.flatnonzero(np.diff(g))+1)
 for idx in groups:
    W,H=a[idx[0],2:4];N=W*H;zs=a[idx,5]+a[idx,6]*W
    if len(idx)<24:continue
    yield label[idx[0]],W,H,zs,X[idx,:W],Y[idx,:H],w[idx],ix[idx]
def mat(X,Y,zs,ws,N):
 c=np.bincount(zs,ws,minlength=N)
 def calc(x):
    return np.stack([np.bincount(zs,ws*v,minlength=N)for v in x.T],axis=1)
 return c,calc(X),calc(Y)
def testfit(dataset,tags,cuts,scale,regular):
 out={v:{}for v in cuts}
 for l,W,H,z,X,Y,ww,lbl in prices(dataset,tags):
    N=W*H
    if N>256:continue
    w=ww**scale;w=w/(w.mean()+1.e-7)
    u,A,B=mat(X,Y,z,w,N)
    A=A[:,None,:]+B[:,:,None];A=A.reshape(N,N)
    D=np.diag(A)[:,None]-A
    G=D+D.T
    avg=A.sum(0)/w.sum();G-=regular*np.abs(avg[:,None]-avg[None,:])
    if G.max()<=min(cuts):continue
    s=np.triu(G,1);i,j=np.where(s>min(cuts))
    r=np.argsort(-G[i,j])
    orders={v:np.arange(N)for v in cuts}
    for k in r:
        ii,jj=i[k],j[k]
        for t in cuts:
            v=orders[t]
            if G[ii,jj]>t and v[ii]==ii and v[jj]==jj:v[ii],v[jj]=jj,ii
    for t,v in orders.items():
        if (v!=np.arange(N)).any():out[t][l]=v
 return {p:(tags,1,d)for p,d in out.items()}
def train(params):
 tags,alpha,reg=params
 ds=testfit(dataset,tags,[.4,3,10,30,80],alpha,reg)
 return {tags+'_'+str(alpha)+'_'+str(reg)+'_'+str(x):z for x,z in ds.items()}
def rawscore(d,model):
 a,X,Y,w,ix=d;r=apply(a,model);p=np.arange(len(a))
 delta=(X[p,a[:,5]]+Y[p,a[:,6]]-X[p,r%256]-Y[p,r//256])*w/5000
 arr=np.bincount(ix,delta)
 return arr
def one(k):return mirror(k,{n:apply(read(k),u)for n,u in models.items()})
if __name__=='__main__':
 import pickle
 if 'fit'in sys.argv:
    dataset=terms(learn);devs=terms(dev7)
    tasks=[(t,a,reg)for t in ['','i','im','ih','imh','ivw','imju','imvj','imxv','imvxu','imsvu','imsvjx','imvuad','imxuvw']for a,reg in [(0,1),(.6,0)]]
    with cf.ProcessPoolExecutor(4)as pool:z=list(pool.map(train,tasks))
    d={name:data for t in z for name,data in t.items()}
    rows=[]
    for n,m in d.items():
        dv=rawscore(devs,m)
        rows.append(dict(name=n,n=sum(np.count_nonzero(q!=np.arange(len(q)))for q in m[2].values()),dev=np.mean(dv),floor=np.min(dv),**dict(zip(dev7,dv))))
    write('error_cost.csv',rows)
    for r in sorted(rows,key=lambda q:-q['dev'])[:10]:print(r['name'],r['n'],np.round(list(r.values())[2:],3))
    pk={}
    for r in sorted(rows,key=lambda q:-(q['dev']+.18*q['floor'])):
        if r['name'].split('_')[0]not in pk:pk[r['name'].split('_')[0]]=r['name']
    labels=list(pk.values())
    for r in sorted(rows,key=lambda q:-q['dev']):
        if r['name']not in labels and len(labels)<25:labels.append(r['name'])
    models={n:d[n]for n in labels}
    with open('pairs.pkl','wb')as fp:pickle.dump(models,fp)
 else:
    with open('pairs.pkl','rb')as fp:models=pickle.load(fp)
 if 'test'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:out=list(pool.map(one,dev7))
    show(out,'pairs.csv')
