from envelope import *
# P2 and P4 banks. Selection uses a common rule across both members of a class.
def phase_menu(K):
 opts=menus(K)
 names=['old','c12','c15','c18','c20','r12','r15','r17','r20','m14','m18','j12_14','j14_18','j18_14','j20_18']
 opts=[z for z in opts if z[0]in names]
 return opts
def condition(data,tag):
 X,O,L,w,sc,sh,po,It,ty,size=data
 if tag=='all':return L*0
 if tag=='intra':return It
 if tag=='span':return (L>=8)*1+(L>=32)+(L>=128)
 if tag=='end':return (4*(L+1)>=size)*1+(16*(L+1)>=size)+(2*(L+1)>=size)
 if tag=='basis':return (ty>0)*1+(ty>3)
 if tag=='grid':return (size>=64)*1+(size>=256)
 if tag=='occ':return 2*It+1*((L+1)*4>=size)
 if tag=='joint':return 2*It+(ty>0)
 raise ValueError(tag)
def phasecost(data,K,tax=1.,M=15,policy=None):
 X,O,L,w,sc,sh,po,It,ty,size=data
 P,S=positions(X,O,L,w,sc,sh,M,tax)
 opts=phase_menu(K);B=len(opts);N=len(L);G=2*K-1
 ph1,ph0=np.divmod(np.arange(B*B),B)
 stride=np.maximum(0,(L-1)//G);base=S+L;first=P[base,0]
 d=np.full((N,4,1),BIG);d[:,0,0]=first[:,1];d[:,1,0]=np.minimum(first[:,0],first[:,2])
 for j in range(1,G):
    i=np.flatnonzero(L-stride*G>j);d[i]=compose(d[i],scalar(P[base[i]-j]))
 d=np.repeat(d,B*B if policy is None else policy.shape[1],2)
 kk=np.repeat(np.arange(N),stride)
 low=1+G*(np.arange(len(kk))-(np.cumsum(stride)-stride)[kk])
 hi=S[kk]+low+G-1;E=hi[:,None]-np.arange(G)
 r=np.column_stack([cent(1,o,sc,sh) for o in [0,1]]);ex=tr[:,1]
 if len(kk)>0:
    R,H=group(P[E],K)
    act=costP(X[E[:,::2]],r[kk],K,w[kk],opts,tax)
    assert np.allclose(H[:,np.arange(4),ex],act[:,[0,1,0,1],0],atol=2e-7)
    offsets=np.cumsum(stride)
    for j in range(1,stride.max()+1):
        i=np.flatnonzero(stride>=j);p=offsets[i]-j
        q=d[i];y=compose(q,R[p])
        for z in range(4):
            s=ph0 if z%2==0 else ph1
            a=act[p,z%2][:,s] if policy is None else act[p[:,None],z%2,s[policy[i]]]
            y[:,ex[z]]=np.minimum(y[:,ex[z]],q[:,z]+a)
        d[i]=y
 i=np.flatnonzero(L>0);d[i]=compose(d[i],scalar(P[S[i]]))
 val=d.min(1)
 return val[:,0,None]-val
def controls(k,K):
 data=sample(k);g=phasecost(data,K);p=phase_menu(K);m=len(p)
 direct,n=evaldata(data,K,p)
 assert np.allclose(direct,g[:,np.arange(m)*(m+1)],atol=1.e-7)
 print(k,K,round(g.max(1).sum()*100/bits(k),4),round(g.sum(0).max()*100/bits(k),5),flush=True)
 return g*100/bits(k),data[2:]
def us(v):return v.split(':')[0]
def fit_phase(K):
 keys=main()[:4];src={k:controls(k,K) for k in keys}
 rows=[];freeze=[];opt=phase_menu(K);B=len(opt)
 names=['all','intra','span','end','basis','grid','occ','joint']
 for tag in names:
    dataset={k:condition((None,None,*v[1]),tag)for k,v in src.items()}
    n=max(int(v.max())for v in dataset.values())+1
    scores={k:np.vstack([g[t==i].sum(0)for i in range(n)]) for (k,(g,_)),t in zip(src.items(),dataset.values())}
    for label in ['split','common']:
        a0=np.arange(B**2)if label=='split'else np.arange(B)*(B+1)
        def learn(ks):
            sc=np.mean([scores[k]for k in ks],axis=0)
            return a0[np.argmax(sc[:,a0],axis=1)]
        ids=learn(keys)
        for i,id in enumerate(ids):
            freeze.append(dict(K=K,tag=tag,label=label,group=i,code=id,even=opt[id%B][0],odd=opt[id//B][0]))
        for k in keys:
            alt=learn([j for j in keys if orig()[k]['title']!=orig()[j]['title']])
            g=src[k][0];i=np.arange(len(g));p=dataset[k]
            rows.append(dict(k=k,K=K,tag=tag,label=label,groups=n,fit=g[i,ids[p]].sum(),xval=g[i,alt[p]].sum(),refit=scores[k][:,a0].max(1).sum(),free=g[:,a0].max(1).sum(),mean24=g[i,ids[p]].sum()-2400/bits(k)))
    for name in ['common','split']:
        sub=[r for r in rows if r['label']==name and r['tag']==tag]
        print(K,tag,name,np.round([np.mean([r[g]for r in sub])for g in ['fit','xval','refit','free']],5),flush=True)
 return rows,freeze
if __name__=='__main__':
 with ProcessPoolExecutor(2)as pool:results=list(pool.map(fit_phase,[2,4]))
 write('adaptive_fit',sum([v[0]for v in results],[]));write('adaptive_map',sum([v[1]for v in results],[]))
