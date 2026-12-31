from cohort import *
import numpy as np,lightgbm as lgb,math
from scipy.special import logit
options=dict(objective='binary',num_threads=1,force_col_wise=True,deterministic=True,seed=1017,verbosity=-1,boost_from_average=False)
from scipy.special import expit
def run(g):
    base=R/'dictionary'; a=np.memmap(R/'fit'/f'{g}.u16','<u2',mode='r').reshape(-1,241)
    x=np.ascontiguousarray(a[:,:-1],dtype='f4')
    r=logit((a[:,1].astype('f8')+.5)/512.);y=a[:,-1].astype('i4')
    params=dict(options,num_leaves=26,max_depth=7,max_bin=96,learning_rate=.12,min_data_in_leaf=112,lambda_l2=14,min_gain_to_split=2.)
    # E10.fit only. Filter test columns by total gain in the single joint proposal.
    u=lgb.train(params,lgb.Dataset(x,label=y,init_score=r),num_boost_round=80)
    s=u.predict(x,raw_score=True,num_threads=1);q=expit(r+s)
    assert np.all(np.isfinite(q)) and not np.all(q==y)
    q.astype('<f4').tofile(base/f'{g}.f32')
    feats=u.feature_importance('gain');idx=[int(i)for i in np.argsort(-feats,kind='stable')[:64]if feats[i]>0]
    pool={}
    for t in u.dump_model()['tree_info']:
        def read(v):
            if 'leaf_value'in v:return
            c=v['split_feature'];b=math.floor(v['threshold'])
            if c in idx:pool[c,b]=pool.get((c,b),0.)+float(v['split_gain'])
            read(v['left_child']);read(v['right_child'])
        read(t['tree_structure'])
    cuts=[]
    for i in idx:
        seq=sorted([(w,j)for (c,j),w in pool.items()if c==i],reverse=True)[:16]
        for w,j in seq:cuts.append((i,j))
    write(base/f'{g}.tests',''.join(f'{i} {b}\n'for i,b in cuts))
    u.save_model(str(base/f'{g}.lgb'))
    print('fit dictionary',g,len(idx),len(cuts),flush=True)
if __name__=='__main__':
    if not (R/'fit/coverage.csv').exists():
        compile_cpp('features')
        subprocess.run([R/'features',R,','.join(FITTING)],check=True)
    base=R/'dictionary';base.mkdir(exist_ok=True)
    with futures.ThreadPoolExecutor(4)as p:list(p.map(run,[12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8]))
    write(base/'identity.json',json.dumps({q.name:sha(q)for q in sorted(base.glob('*'))if q.suffix!='.json'},indent=1));sync()

