from common103 import *
import numpy as np,lightgbm as lgb,math
from scipy.special import logit,expit
def aux(g):
    a=np.memmap(R/f'fit/{g}.u16','<u2',mode='r').reshape(-1,241)
    b=np.memmap(R/f'trail/{g}.u16','<u2',mode='r').reshape(-1,96)
    c=np.memmap(R/f'horizon/{g}.u16','<u2',mode='r').reshape(-1,64)
    z=R/'teach'
    if (z/f'{g}.tests').exists():return
    # Drop the two effective probabilities, their aliases and accumulated truth feedback.
    subset=[i for i in range(400) if i not in (100,101,104,106,107,108,109,204,207,228,239,380) and not 112<=i<128 and not 321<=i<328]
    x=np.asarray(np.c_[a[:,:240],b,c][:,subset],dtype='f4',order='C')
    base=logit((a[:,1]+.5)/512);y=np.array(a[:,240],dtype='i4')
    params=dict(objective='binary',num_threads=1,force_col_wise=True,deterministic=True,seed=1017,verbosity=-1,boost_from_average=False,
       num_leaves=26,max_depth=7,max_bin=96,learning_rate=.12,min_data_in_leaf=112,lambda_l2=14,min_gain_to_split=2.)
    u=lgb.train(params,lgb.Dataset(x,label=y,init_score=base),num_boost_round=80)
    q=expit(base+u.predict(x,raw_score=True,num_threads=1))
    assert np.all(np.isfinite(q))
    q.astype('<f4').tofile(z/f'{g}.f32')
    gains=u.feature_importance('gain');chosen={int(i) for i in np.argsort(-gains,kind='stable')[:68]if gains[i]>0}
    pool={}
    def collect(v):
        if 'leaf_value'in v:return
        c=int(v['split_feature']);t=math.floor(v['threshold'])
        if c in chosen:pool[c,t]=pool.get((c,t),0)+float(v['split_gain'])
        collect(v['left_child']);collect(v['right_child'])
    for t in u.dump_model()['tree_info']:collect(t['tree_structure'])
    cuts=[(subset[k],t)for k in sorted(chosen) for w,t in sorted([(v,t)for (i,t),v in pool.items()if i==k],reverse=True)[:16]]
    u.save_model(str(z/f'{g}.lgb'))
    write(z/f'{g}.tests',''.join(f'{i} {t}\n'for i,t in cuts))
    print(g,len(y),sum(i>=336 for i,t in cuts),flush=True);sync()
def main():
    (R/'teach').mkdir(exist_ok=True)
    if not (R/'horizon/coverage.csv').is_file():
        compile_cpp('rise')
        subprocess.run([R/'rise',R,','.join(FITTING)],check=True)
    assert sha(R/'horizon/coverage.csv')==sha(R/'fit/coverage.csv');sync()
    with futures.ThreadPoolExecutor(3)as p:list(p.map(aux,[12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8]))
    write(R/'teach/seal.json',json.dumps({f.name:sha(f)for f in (R/'teach').iterdir()if f.suffix in ('.lgb','.f32','.tests')},indent=1));sync()
if __name__=='__main__':main()

