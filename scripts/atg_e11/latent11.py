"""Two kinds of side information for transform signs. No access to reconstructed samples by the entropy decoder."""
from common11 import *
import numpy as np
bag=R/'twostage'
def traces(a):
    # Rows are vector instances, not individual bins. Resolve the most isolated axis
    # or the original axis at the best admissible vertex. Equal scores favor lower index.
    m=a[:,7];y=a[:,9];c=a[:,24:].copy()
    x=np.arange(16)[None,:];idx=np.arange(len(y))
    c[x>=(1<<m)[:,None]]=2**61
    out=np.zeros((len(y),4,6),'i')
    for mode in (0,1):
        mask=np.zeros(len(y),'i');code=np.zeros(len(y),'i')
        for j in range(4):
            u=(x&mask[:,None])==(y&mask)[:,None]
            costs=np.where(u,c,2**61)
            best=np.argmin(costs,axis=1);price=costs[idx,best]
            if mode:
                # An alternative's disagreement marks each axis it can change.
                # First occurrence of each disagreement is that axis's gap.
                gaps=np.stack([np.where(((x^best[:,None])>>b)&1,costs,2**61).min(1)-price for b in [3,2,1,0]],axis=1)
                gaps[gaps>2**60]=-1
                bit=3-np.argmax(gaps,axis=1)
            else:bit=np.maximum(0,m-j-1)
            active=j<m
            side=((x^best[:,None])>>bit[:,None])&1
            other=np.where(side,costs,2**61).min(1)
            q=((best^y)>>bit)&1
            out[:,j,mode]=np.where(active,q,0)
            if mode==0:
                out[:,j,3]=np.minimum(2**30,(other-price)>>8)
                out[:,j,4]=price>>8
            mask|=(1<<bit)*active;code=2*code+q
        assert np.all(mask==(1<<m)-1)
    assert np.all(np.sum(out[:,:,0]*(1<<np.arange(3,-1,-1)),1)>>(4-m)==a[:,11])
    rank=(c<c[idx,y,None]).sum(1)
    out[:,:,2]=(rank[:,None]>>np.maximum(0,m[:,None]-1-np.arange(4)))&1
    return out
def matrix(k):
    a=np.fromfile(R/'rank'/k/'sign.bin','<u4').reshape(-1,40).astype(np.int64)
    out=traces(a)
    i,j=np.nonzero(np.arange(4)<a[:,7,None])
    e=a[i];pos=e[:,16:20];amp=e[:,12:16]
    x=pos&255;y=pos>>8
    # No true signs, sample-dependent costs or dequantized coefficients in early information.
    # Frame type is the initial random-access picture indicator, not an absolute frame number.
    val=np.c_[e[:,0]==0,e[:,1:9],e[:,10],j,amp,x,y,a[i,12+j],
              a[i,16+j]&255,a[i,16+j]>>8,amp.sum(1),amp.max(1),e[:,4]*e[:,5],(e[:,4]*e[:,5])/(e[:,6]+1),amp[:,0]/(amp.sum(1)+1)]
    data=[]
    for mode in range(3):
        seq=out[:,:,mode];prev=np.c_[np.zeros(len(a),'i'),np.cumsum(seq*np.array([8,4,2,1]),axis=1)[:,:3]]
        data.append(prev[i,j])
    return val.astype('f4'),out[i,j],np.array(data).T
def study():
    os.environ['MPLCONFIGDIR']=str(R/'mpl')
    import lightgbm as lgb
    bag.mkdir(exist_ok=True)
    audit=rows(R/'diagnosis/rank_records.csv');assert all(int(t['sign_order_errors'])==0 for t in audit)
    stats={x['case']:x for x in rows(R/'cases.csv')}
    def design(a,y,b,mode):
        k=[0,0,1,2,0][mode]
        included=a[:,:11] if mode==0 else a
        if mode==4:included=np.c_[included,y[:,3:5],y[:,3]/(y[:,4]+.01)]
        return np.c_[included,b[:,k]],y[:,k]
    chunks=[matrix(x['case']) for x in audit if x['scope'] in FITTING]
    fit=[np.concatenate(s) for s in zip(*chunks)];del chunks
    nets=[]
    for mode in range(5):
        x,y=design(*fit,mode)
        params=dict(objective='binary',num_threads=2,force_col_wise=True,deterministic=True,seed=1417,verbosity=-1,num_leaves=15,max_depth=6,max_bin=63,learning_rate=.10,min_data_in_leaf=440,lambda_l2=32,min_gain_to_split=3.)
        nets.append(lgb.train(params,lgb.Dataset(x,label=y),num_boost_round=70))
        nets[-1].save_model(str(bag/f'{mode}.lgb'))
        print('trained',mode,len(y),flush=True)
    del fit
    ret=[]
    for t in audit:
        if t['scope']in FITTING:continue
        k=t['case'];cur=float(t['price']);total=int(stats[k]['bits'])
        vals=matrix(k)
        for mode,name in enumerate(['shape','levels','isolation','rank','late']):
            x,y=design(*vals,mode);p=nets[mode].predict(x,num_threads=2)
            cost=float(-np.log2(np.where(y,p,1-p)).sum())
            ret.append(dict(scope=t['scope'],case=k,category=stats[k]['category'],variant=name,reference=cur,bits=total,points=len(y),nominal=cost,saving_pct=100*(cur-cost)/total))
    dump(bag/'points.csv',ret)
    summary=[]
    for label,scopes in [('main',DEV),('ce',PRIMARY),('check',CHECK)]:
        for name in ['shape','levels','isolation','rank','late']:
            r=[u['saving_pct']for u in ret if u['scope']in scopes and u['variant']==name]
            summary.append(dict(scope=label,variant=name,n=len(r),avg=float(np.mean(r)),lo=min(r),hi=max(r)))
    dump(bag/'means.csv',summary);print(summary);sync()
if __name__=='__main__':study()
