"""A0 source tests. Every row is an independent fit from Current's immutable probabilities."""
from hub import *
import numpy as np,lightgbm as lgb,math
from scipy.special import logit
out=R/'A0'
parts=dict(P=range(3,16),H=range(16,40),S=range(40,80),F=range(80,96),A=range(96,128),K=range(128,176),
           V=[*range(176,201),*range(208,220)],R=range(250,282),M=[*range(228,233),*range(238,250),*range(282,320)])
names=['base','baseT','baseK','H','P','S','F','V','R','M','A','K','SF','PH','VRM','PHSFAK','PHSFAKVRM','PHSFKVRM']
temporal={'baseT','V','R','M','VRM'}
coeff={'baseK','K'}
def fields(name):
    return sorted({0,1,2}|set(i for k in ('' if name.startswith('base')else name)for i in parts[k]))
def spec():
    return dict(names=names,features={m:fields(m)for m in names},temporal=sorted(temporal),coeff=sorted(coeff),coeff_families=[10,11,12,13,16],
        training=FITTING,development=DEV,assessment=PRIMARY,extra=CHECK,parameters=options,steps=steps,
        input_sha={str(f.relative_to(W)):sha(f)for f in [T/'models.py',T/'features.cpp',T/'hub.py',T/'capture.py',T/'capture.h',W/'source/Lib/CommonLib/E10/Evidence.h',W/'source/Lib/CommonLib/E10/Observation.h',R/'cases.csv',R/'fit/coverage.csv']})
options=dict(objective='binary',num_leaves=16,max_depth=6,learning_rate=.14,min_data_in_leaf=138,max_bin=64,lambda_l2=12.,min_gain_to_split=2.5,num_threads=1,
             force_col_wise=True,deterministic=True,seed=1017,verbosity=-1,boost_from_average=False)
steps=32
def fit(pair):
    m,g=pair;f=out/m/f'{g}.trees'
    if f.exists()and f.stat().st_size:return
    if m in coeff and g not in (10,11,12,13,16):write(f,'0\n');return
    a=np.memmap(R/'fit'/f'{g}.u16','<u2',mode='r').reshape(-1,321)
    idx=a[:,2]==1 if m in temporal else slice(None)
    u=fields(m);x=np.ascontiguousarray(a[:,u].T[:,idx].T,dtype='f4')
    if len(x)<276:write(f,'0\n');return
    p=logit((a[idx,1].astype('f8')+.5)/512.)
    y=a[idx,-1].astype('i4');assert y.max()<=1
    b=lgb.Dataset(x,label=y,init_score=p)
    booster=lgb.train(options,b,num_boost_round=steps)
    # One single score per bin, FP replaced by signed integer leaves on a 1/4096 log-odds grid.
    trees=[]
    for t0 in booster.dump_model()['tree_info']:
        tree=[]
        def append(v):
            i=len(tree);tree.append(None)
            if 'leaf_value'in v:
                w=int(round(4096*v['leaf_value']));assert abs(w)<32768
                tree[i]=(65535,0,0,0,w)
            else:
                assert v['decision_type']=='<='and v['missing_type'] in ('None','NaN')
                col=u[v['split_feature']];cut=math.floor(v['threshold'])
                assert 0<=cut<65535
                left=append(v['left_child']);right=append(v['right_child']);tree[i]=(col,cut,left,right,0)
            return i
        append(t0['tree_structure'])
        assert len(tree)<32
        trees.append(str(len(tree))+'\n'+'\n'.join(' '.join(map(str,v))for v in tree))
    write(f,str(len(trees))+'\n'+'\n'.join(trees)+'\n')
def whole():
    import concurrent.futures
    out.mkdir(exist_ok=True)
    x=json.dumps(spec(),indent=2)+'\n';man=out/'fixed.json'
    if man.exists():assert man.read_text()==x
    else:write(man,x)
    sync()
    with concurrent.futures.ThreadPoolExecutor(4)as workers:
        for m in names:
            tasks=[(m,g)for g in [12,13,10,0,2,1,3,4,6,9,16,7,14,15,8,11,5,17,18,19]]
            list(workers.map(fit,tasks))
            print(time.asctime(),m,sum(f.stat().st_size for f in (out/m).glob('*.trees')),flush=True)
            sync()
    write(out/'weights.json',json.dumps({str(v.relative_to(out)):sha(v)for v in sorted(out.glob('*/*.trees'))},indent=1));sync()
if __name__=='__main__':whole()
