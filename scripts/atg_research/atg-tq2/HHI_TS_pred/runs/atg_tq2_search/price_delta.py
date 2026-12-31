from data import *
import io
import numpy as np
def raw(k):
    src=R/'real'/k
    rec=json.loads((src/'receipt.json').read_text())
    assert rec['input']==cat[k]['sha256']and rec['frames']==int(cat[k]['frames'])and sha(src/'costs.csv')==rec['table']
    values=(src/'costs.csv').read_bytes().replace(b'\\n',b'\n')
    a=np.loadtxt(io.BytesIO(values),delimiter=',',skiprows=1)
    assert len(a)%25==0
    a=a.reshape(-1,25,22)
    assert (a[:,:,0]==np.arange(1,len(a)+1)[:,None]).all()
    assert (a[:,1:,10]==np.arange(24)//4).all()and (a[:,1:,11]==np.arange(24)%4).all()
    assert (a[:,0,12]==0).all()and (a[:,1:,12]==1).all()
    assert (a[:,0,21]==0).all()and np.all(a[:,0,18]>0)
    prev=R.parent/'atg_tq2_dq'
    obs=np.loadtxt(prev/'pixels'/k/'sse.csv',delimiter=',',skiprows=1)
    assert np.array_equal(obs[:,1:8],a[:,0,1:8])
    assert np.array_equal(obs[:,11],a[:,0,15])and np.array_equal(obs[:,18],a[:,0,16])
    if (prev/'observe'/k/'costs.csv').exists():
        base=np.loadtxt(prev/'observe'/k/'costs.csv',delimiter=',',skiprows=1).reshape(-1,20,19)
        assert np.array_equal(base[:,:5,:16],a[:,:5,:16])
        assert np.allclose(base[:,:5,16],a[:,:5,17])
    return a
def data(k):
    a=raw(k)
    price=a[:,:,17]
    cost0=a[:,:,15]/a[:,:,18]+price
    cost=a[:,:,16]/a[:,:,18]+price
    id0=np.arange(len(a))
    def pick(allowed,X):
        ix=[0]+[4*i+j for i in allowed for j in range(1,5)]
        return np.array(ix)[np.argmin(X[:,ix],1)]
    masks={'old':[0],'common':[0,1],'neutral':[0,2],'estimated':[0,5],'extremes':[0,3,4],'three':[0,2,3,4],'union':[0,1,2,3,4,5]}
    old=pick(masks['old'],cost);ori=pick(masks['old'],cost0)
    sc=int(cat[k]['bits']);rows=[]
    for name,domains in masks.items():
        q=pick(domains,cost);p=pick(domains,cost0)
        gain=cost[id0,old]-cost[id0,q];init=cost0[id0,ori]-cost0[id0,p]
        extra=cost[id0,p]-cost[id0,q]
        eff=price[id0,old]-price[id0,q]
        v=a[id0,old,16]-a[id0,q,16]
        assert gain.min()>-1e-6 and extra.min()>-1e-6
        total=cost[:,0]-cost[id0,q]
        row=dict(case=k,role=cat[k]['scope'],model=name,tu=len(a),reference=sc,
                 new_wins=int((gain>1e-6).sum()),actual_gain=gain.sum(),equiv_pct=100*gain.sum()/sc,
                 bits_saved=eff.sum(),sse_decrease=v.sum(),curr_gain=init.sum(),curr_pct=100*init.sum()/sc,
                 net_interaction=gain.sum()-init.sum(),mispriced=int((extra>1e-6).sum()),misprice_bits=extra.sum(),
                 misprice_pct=100*extra.sum()/sc,from_source=total.sum(),qfirst=gain[a[:,0,1]==0].sum(),
                 new_origins=int((a[id0,q,10]>0).sum()),median_g=statistics.median(gain[gain>1e-6]) if (gain>1e-6).any()else 0.,
                 phase0_sse=a[id0,old,16].sum(),selected_sse=a[id0,q,16].sum())
        rows.append(row)
    return rows
def summary(a):
    result=[]
    for label in ['main','hold','both']:
        for name in dict.fromkeys(x['model']for x in a):
            z=[v for v in a if v['model']==name and label in ('both',v['role'])]
            total=lambda k:sum(v[k]for v in z)
            ans={k:total(k)for k in ('tu','reference','new_wins','actual_gain','bits_saved','sse_decrease','curr_gain','net_interaction','mispriced','misprice_bits','from_source','qfirst')}
            ans.update(scope=label,method=name,pooled_pct=100*total('actual_gain')/total('reference'),mean_pct=statistics.mean(v['equiv_pct']for v in z),misprice_pct=statistics.mean(v['misprice_pct']for v in z))
            result.append(ans)
            print(label,name,ans['tu'],ans['new_wins'],*(round(float(ans[k]),5)for k in ('actual_gain','pooled_pct','mean_pct','net_interaction','misprice_bits','misprice_pct')))
    return result
if __name__=='__main__':
    a=[z for k in selected(['main','hold'])for z in data(k)]
    b=summary(a)
    save(R/'shadow.csv',a);save(R/'shadow_summary.csv',b)
