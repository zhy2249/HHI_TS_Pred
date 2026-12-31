from latent11 import bag as oldbag,matrix
from common11 import *
import numpy as np
from scipy.special import logit,expit
bag=R/'resolution'
def expand(k):
    a,y,b=matrix(k)
    n=next(n for _,key,n,p in sources()if key==k)
    e=np.concatenate([np.fromfile(R4/'trace'/k/f'{i}.events','u1').reshape(-1,58)for i in range(n)])
    ctx=e[:,0].astype('i')+256*e[:,1].astype('i')
    f=e[(ctx>=1299)&(ctx<1307)]
    assert np.array_equal(f[:,-1],y[:,0])
    x=f.view('<u2')
    raw=x[:,1]
    p=logit((raw+.5)/512)
    t=np.c_[a,b[:,0],x[:,:6],x[:,9:14],f[:,29:57]]
    late=np.c_[y[:,3:5],y[:,3]/(y[:,4]+.01),y[:,3]/(a[:,11]+.1)]
    return t.astype('f4'),late.astype('f4'),p,y[:,0]
def study():
    bag.mkdir(exist_ok=True)
    os.environ['MPLCONFIGDIR']=str(R/'mpl')
    import lightgbm as lgb
    audit=rows(R/'diagnosis/rank_records.csv')
    stats={x['case']:x for x in rows(R/'cases.csv')}
    z=[expand(x['case'])for x in audit if x['scope']in FITTING]
    a,b,p,y=[np.concatenate(v) for v in zip(*z)];del z
    nets=[]
    for late,base in enumerate([a,np.c_[a,b]]):
        params=dict(objective='binary',num_threads=2,force_col_wise=True,deterministic=True,seed=1417,verbosity=-1,boost_from_average=False,num_leaves=19,max_depth=6,max_bin=63,learning_rate=.1,min_data_in_leaf=264,lambda_l2=22,min_gain_to_split=3.)
        nets.append(lgb.train(params,lgb.Dataset(base,label=y,init_score=p),num_boost_round=80))
        nets[-1].save_model(str(bag/f'{late}.lgb'))
        print('trained',late,len(y),flush=True)
    q=[]
    for t in audit:
        if t['scope']in FITTING:continue
        k=t['case'];a,b,p,y=expand(k);cur=float(t['price']);total=int(stats[k]['bits'])
        for late,x in enumerate([a,np.c_[a,b]]):
            v=expit(p+nets[late].predict(x,raw_score=True,num_threads=2))
            cost=float(-np.log2(np.where(y,v,1-v)).sum())
            q.append(dict(scope=t['scope'],case=k,variant=['early','late'][late],reference=cur,bits=total,points=len(y),nominal=cost,saving_pct=100*(cur-cost)/total))
    dump(bag/'points.csv',q)
    rows1=[]
    for label,scopes in [('main',DEV),('ce',PRIMARY),('check',CHECK)]:
        for name in ['early','late']:
            r=[u['saving_pct']for u in q if u['scope']in scopes and u['variant']==name]
            rows1.append(dict(scope=label,variant=name,n=len(r),avg=float(np.mean(r)),lo=min(r),hi=max(r)))
    dump(bag/'means.csv',rows1);print(rows1);sync()
if __name__=='__main__':study()
