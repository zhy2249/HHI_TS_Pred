from foundation import *
sys.path.insert(0,str(r/'py'))
import numpy as np
import lightgbm as lgb
from scipy.special import expit,logit
def collect(tags):
    arrays=[];cohorts=[];ticks=[]
    for tag,k,n,p in cases():
        if tag not in tags:continue
        folder=r/'sign'/k;receipt=json.loads((folder/'checked.json').read_text())
        assert receipt['count']==receipt['ordered'] and receipt['sign']['input']==sha(p/'input.bin')
        path=folder/'rec.u32'
        assert sha(path)==receipt['files']['rec.u32']
        m=np.fromfile(path,dtype='<u4').reshape(-1,22)
        req=[]
        for i in range(n):
            ev=np.fromfile(p/f'{i}.ev',dtype=[('ctx','<u2'),('st','<u2'),('v','<u2'),('lp','u1'),('x','u1')])
            z=ev[ev['ctx']<1362]
            a=np.fromfile(p/f'{i}.view',dtype='<u2').reshape(-1,44)
            base=np.fromfile(r/'rows'/k/f'{i}.m',dtype='<u2')
            ids=np.where((a[:,0]==3996)|(a[:,0]==4000))[0]
            req.append(np.column_stack((z['x'][ids],base[ids],z['st'][ids]>>6,z['ctx'][ids],np.full(len(ids),i))))
        ordinary=np.vstack(req)
        assert len(m)==len(ordinary)and np.array_equal(m[:,6],ordinary[:,0]),k
        assert np.array_equal(m[:,15],(m[:,16]>m[:,18]).astype(np.uint32))
        a=np.column_stack((m,ordinary[:,1:]))
        d=r/'sign'/k
        a.astype('<u4').tofile(d/'paired.bin')
        arrays.append(a);cohorts.append((tag,k));ticks.append(len(a))
    return np.vstack(arrays).astype(np.int64),np.repeat(np.arange(len(ticks)),ticks),cohorts
def features(x):
    # c0/c1 are minima over all future possibilities, never the actual future sign suffix.
    A=x[:,16];B=x[:,18];C=x[:,17];D=x[:,19]
    has=x[:,4]-x[:,5]>1
    lo=np.minimum(A,B);hi=np.maximum(A,B)
    d=hi-lo;energy=hi+lo
    u=np.where(has,np.where(A>B,D-B,C-A),0)
    v=np.where(has,np.where(A>B,C-A,D-B),0)
    n=x[:,7]+x[:,8]
    t=np.maximum(1,x[:,11])
    z=dict(comp=x[:,3],K=x[:,4],order=x[:,5],w=x[:,7],h=x[:,8],intra=x[:,9],qp=x[:,10],level=t,px=x[:,12],py=x[:,13],
          base=x[:,14],prediction=x[:,15],num=x[:,20]&65535,ng=x[:,20]>>16,transform=x[:,21],ctx=x[:,24],
          best=lo,delta=d,energy=energy,relative=d/(energy+1),soft=d/(lo+1),
          per=d/n,normal=d/np.sqrt(n),relativeAmplitude=d/(t*np.exp2((x[:,10]-64)/6)+1),
          gap0=u,gap1=v,norm0=u/(energy+1),norm1=v/(energy+1),spread=(u-v)/(u+v+1))
    return z
def logloss(p,y):
    return -np.log2(np.where(y,p,1-p))
def study(tags):
    a,ix,keys=collect(tags)
    y=a[:,6]
    m=(a[:,22]+.5)/512
    ref=logloss(m,y)
    feats=features(a)
    cat=np.array([x[0]for x in keys])[ix]
    fit=np.where(np.isin(cat,['fit','transfer']))[0]
    X=np.stack(list(feats.values()),axis=1).astype('float32')
    print('samples',len(X),len(fit),flush=True)
    controls={}
    # A tiny table without the original CABAC state, plus two diagnostic models
    for k,grp in [('confidence',['ctx','relative','delta','intra','K','order','level','qp','w','h']),('all',list(feats.keys()))]:
        inds=[list(feats).index(i)for i in grp]
        tr=lgb.Dataset(np.ascontiguousarray(X[fit][:,inds]),label=y[fit])
        model=lgb.train(dict(objective='binary',learning_rate=.12,num_leaves=19,max_depth=6,max_bin=95,min_data_in_leaf=170,
                             lambda_l2=8.,min_gain_to_split=2.5,num_threads=3,verbosity=-1,force_col_wise=True,seed=921),
                        tr,num_boost_round=64)
        gain=model.feature_importance('gain')
        print(k,[(grp[i],round(gain[i]))for i in np.argsort(-gain)[:8]],flush=True)
        model.save_model(str(r/'sign'/(k+'.txt')))
        controls[k]=model.predict(np.ascontiguousarray(X[:,inds]),num_threads=3)
    # Shared discretisation of the two minima. No path costs are explicitly transmitted.
    index=(a[:,24]*17+np.minimum(16,(feats['relative']*32).astype(int)))
    cnt=np.bincount(index[fit],minlength=1362*17);pos=np.bincount(index[fit],y[fit],minlength=1362*17)
    controls['table']=(pos[index]+3)/(cnt[index]+8)
    summ=[]
    base={v['key']:int(v['m'])for v in rows(result/'replay.csv')}
    for k,u in controls.items():
        gain=ref-logloss(u,y)
        for q in sorted(tags):
            active=cat==q
            print(k,q,round(ref[active].sum()),round(gain[active].sum()),round(100*gain[active].sum()/sum(base[name]for s,name in keys if s==q),4))
        for i,(sc,key)in enumerate(keys):
            x=ix==i
            summ.append(dict(method=k,scope=sc,case=key,n=x.sum(),old=ref[x].sum(),saved=gain[x].sum(),pct=100*gain[x].sum()/base[key]))
    save(r/'sign/summary.csv',summ)
if __name__=='__main__':study(set(sys.argv[1].split(',')))
