from common11 import *
from collections import Counter
import numpy as np,math
def endpoint():
    folder=R/'diagnosis';folder.mkdir(exist_ok=True)
    shown={x['case']:x for x in rows(R/'marks.csv')};dots=[];loss=[];volume=[]
    for x in rows(R/'splice.csv'):
        k=x['case'];p=R/'splice_run'/k/'pricing.bin';initial=R/'probe_run'/k/'pricing.bin'
        assert sha(p)==x['prices']
        q=np.fromfile(p,dtype=[('id','<u8'),('v','<i4',10)])
        a=np.fromfile(initial,dtype=[('id','<u8'),('v','<i4',18)])
        z,ix=np.unique(a['id'],return_index=True);v=q['v']
        root=np.flatnonzero(v[:,0]==0)
        assert len(v)==int(x['observations']) and len(root)==int(shown[k]['eligible']) and v[:,1].min()==0
        assert set(z)==set(q['id'][root])and np.array_equal(q['id'][root],a['id'][np.sort(ix)])
        assert np.array_equal(v[root,7]&3,a['v'][np.sort(ix),0])
        base=np.maximum(0,v[:,5]);flags=v[:,6];code=v[:,7];total=v[:,4];fee=v[:,1]/32768
        assert np.array_equal(q['id'],np.repeat(q['id'][root],np.diff(np.r_[root,len(v)])))
        volume.append(dict(case=k,eligible=len(root),anchor_hits=len(a),initial_states=int((v[:,0]==1).sum()),remerges=int((v[:,0]==2).sum()),divergence=int((v[:,1]==0).sum()-len(root)),raw_bits=shown[k]['bits'],stamp=x['prices']))
        bank=[('end0',code&3),('end1',((code>>1)&1)+2*(code&1)),('total',((code^(code>>1))&1)+2*(code&1)),
              ('cycle',((code>>2)^(code>>3))&1|(((code>>3)&1)<<1)),('lanes',(code>>2)&3),('mod3',(code>>4)&3),
              ('binary',(code>>6)&3),('second',(code>>8)&3)]
        for who,labels in bank:
            kind=(v[:,0]!=2) if who in ('end0','end1','total')else np.ones(len(v),bool)
            err=(flags^labels)
            for bits in [1,2]:
                if (bits==1 and who in ('lanes',)) or(bits==2 and who in ('end1','cycle')):continue
                m=np.minimum(base,bits)
                count=np.where(m>=1,err&1,0)+np.where(m>=2,(err>>1)&1,0)
                val=np.where(kind&(count==0)&(m==bits),fee,1000.)
                best=np.minimum.reduceat(val,root)
                for thresh in [5,12,24,48]:
                    active=(total>=thresh)
                    keep=active[root]&(m[root]==bits)
                    exposed=int(keep.sum())
                    dots.append(dict(case=k,code=who,width=bits,thresh=thresh,eligible=exposed,
                      attainable=int(np.sum(keep&(best<1000))),free=int(np.sum(keep&(best==0))),
                      affordable=int(np.sum(keep&(best<bits))),
                      optimistic=float(np.maximum(bits-best[keep],0).sum())))
                    for beta in [0.,.5,1.,2.,3.,5.]:
                        charge=fee+active*(count*beta-m*(1-math.log2(1+2.**(-beta))))
                        z0=charge[root]
                        v0=np.minimum.reduceat(np.where(kind,charge,np.inf),root)
                        gain=-float(v0.sum())
                        if beta==0:assert abs(gain)<1.e-8
                        loss.append(dict(case=k,code=who,width=bits,thresh=thresh,beta=beta,eligible=exposed,
                           gate=int((active[root]&(m[root]>=1)).sum()),unchanged=float(-z0.sum()),net=gain,percent=100*gain/int(shown[k]['bits']),changed=int((v0<z0).sum())))
    dump(folder/'covers.csv',dots);dump(folder/'costs.csv',loss);dump(folder/'coverage.csv',volume)
    print('checked',len(loss),sum(x['eligible']for x in volume),flush=True)
def ranks():
    checks={x['case']:x for x in rows(R/'ranks.csv')}
    arrays=[];raw=[];sinfo=[]
    for sc,k,n,p in sources():
        fn=R/'rank'/k/'sign.bin';assert sha(fn)==checks[k]['hash']
        a=np.fromfile(fn,'<u4').reshape(-1,40).astype('i')
        j=np.arange(len(a))
        rank=((a[:,24:]<a[j,24+a[:,9]][:,None])&(np.arange(16)<(1<<a[:,7,None]))).sum(1)
        got=np.arange(4)[None,:]<a[:,7,None]
        y=((a[:,11,None]>>np.maximum(0,a[:,7,None]-1-np.arange(4)))&1)[got]
        b=((rank[:,None]>>np.maximum(0,a[:,7,None]-1-np.arange(4)))&1)[got]
        # Require the sign events to have the same order as the actual input stream.
        e=np.concatenate([np.fromfile(R4/'trace'/k/f'{i}.events','u1').reshape(-1,58)for i in range(n)])
        ctx=e[:,0].astype('i')+256*e[:,1].astype('i');idx=(ctx>=1299)&(ctx<1307)
        truth=e[idx,-1];r=e[idx,2].astype('i')+256*e[idx,3].astype('i')
        assert len(truth)==len(y) and int(checks[k]['coded'])==len(y)
        mismatched=int(np.sum(y!=truth))
        # Marginal sign entropies below are order independent.
        sinfo.append(dict(scope=sc,case=k,marks=len(a),count=len(y),sign_order_errors=mismatched,price=float(-np.log2((np.where(truth,r,511-r)+.5)/512).sum())))
        raw.append(np.column_stack([a[:,7],a[:,11],rank]))
        arrays.append([sc,k])
    summary=[]
    for name,xs in [('fit',FITTING),('dev',DEV),('primary',PRIMARY),('extra',CHECK)]:
        z=np.concatenate([q for q,(s,k)in zip(raw,arrays)if s in xs])
        for i in range(1,5):
            q=z[z[:,0]==i];n=len(q)
            def entropy(y):
                u=np.bincount(y);p=u[u>0]/n
                return float(-(p*np.log2(p)).sum())
            summary.append(dict(scope=name,m=i,n=n,p0=float(np.mean(q[:,2]==0)),greedy=entropy(q[:,1]),rank=entropy(q[:,2])))
    dump(R/'diagnosis/rank_summary.csv',summary);dump(R/'diagnosis/rank_records.csv',sinfo)
    print('rank labels',sum(x['marks']for x in sinfo),'pair-order discrepancies',sum(x['sign_order_errors'] for x in sinfo))
if __name__=='__main__':endpoint();ranks();sync()
