from common import *
import numpy as np
import lightgbm as lgb
from scipy.special import expit,logit
def train(g,mode,steps=70):
    path=R/mode;path.mkdir(exist_ok=True)
    def load(loc):
        d=np.memmap(R/loc/(str(g)+'.raw'),dtype='<i2',mode='r').reshape(-1,129)
        return d
    x=load('fit');v=load('dev')
    dest=path/f'{g}.txt'
    ix=[i for i in range(128) if np.ptp(x[:8000,i])>0 or i in (0,1,19)]
    if mode=='measure': pass
    if mode=='naked':ix=[i for i in ix if i not in range(16,86) or i==19]
    params=dict(objective='binary',num_threads=4,force_col_wise=True,deterministic=True,verbosity=-1,
                seed=2161,num_leaves=24,max_depth=7,max_bin=64,learning_rate=.14,min_data_in_leaf=135,
                lambda_l2=13,min_gain_to_split=1.7,boost_from_average=False)
    xs=np.ascontiguousarray(x[:,ix],dtype='f4')
    ds=lgb.Dataset(xs,label=x[:,128].astype('i4'),init_score=logit((x[:,1]+.5)/512.))
    m=lgb.train(params,ds,num_boost_round=steps)
    del ds,xs
    model=m.dump_model()
    def tree(n):
        if 'leaf_value'in n:return [-1,round(n['leaf_value']*2048),0,0]
        assert n['decision_type']=='<='
        return [ix[n['split_feature']],int(np.floor(n['threshold'])),n['left_child'],n['right_child']]
    with dest.open('w')as h:
        print(m.num_trees(),file=h)
        for t in model['tree_info']:
            b=[tree(t['tree_structure'])]
            for u in b:
                if u[0]>=0:
                    for i in [2,3]:b.append(tree(u[i]));u[i]=len(b)-1
            print(len(b),file=h)
            for n in b:print(*n,file=h)
    p=(v[:,1]+.5)/512.
    a=m.predict(np.ascontiguousarray(v[:,ix],dtype='f4'),raw_score=True,num_threads=4)
    y=v[:,128]
    lift=lambda q:float(np.log2(np.where(y,q/p,(1-q)/(1-p))).sum())
    value=lift(expit(logit(p)+a))
    gain=m.feature_importance('gain')
    print(mode,g,len(x),len(v),round(value,2),round(100*value/sum(int(q['bits'])for q in cat.values()if q['scope']=='main'),4),[ix[i]for i in np.argsort(-gain)[:16]],flush=True)
if __name__=='__main__':
    for g in (map(int,sys.argv[2:])if len(sys.argv)>2 else (0,3,5,6,1,2,4)):train(g,sys.argv[1])
