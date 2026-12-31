from common11 import *
import numpy as np
out=R/'visit'
def produce(label,classes):
    home=out/label;home.mkdir(exist_ok=True,parents=True)
    seal=home/'sizes.json'
    if not seal.exists():
        with(home/'count.txt').open('w')as f:subprocess.run([R/'visit11',R4/'quad',home,','.join(classes)],stdout=f,check=True)
        write(seal,json.dumps([sha(home/(str(g)+'.block'))for g in range(20)]));sync()
def test():
    # Fit-only thresholds, development clips kept out of training.
    os.environ['MPLCONFIGDIR']=str(R/'mpl')
    import lightgbm as lgb
    from scipy.special import logit,expit
    absent={100,101,104,106,107,108,109,110,111,204,207,228,239,380}
    base=[k for k in range(336)if k not in absent and not 112<=k<128 and not 321<=k<328]
    profiles=[('old',base),('events',base+list(range(336,384)))]
    targets={x['case']:int(x['bits'])for x in rows(R/'cases.csv')}
    labels=(out/'dev/cohort.txt').read_text().splitlines()
    joint=[];usage=[]
    for g in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19]:
        src=np.memmap(out/'fit'/(str(g)+'.block'),'<u2',mode='r').reshape(-1,386)
        dst=np.memmap(out/'dev'/(str(g)+'.block'),'<u2',mode='r').reshape(-1,386)
        for name,idx in profiles:
            h=out/(name+str(g)+'.model')
            if not h.exists():
                x=np.ascontiguousarray(src[:,idx],dtype='f4')
                score=logit((src[:,1]+.5)/512)
                m=lgb.train(dict(objective='binary',learning_rate=.125,num_leaves=25,max_depth=7,max_bin=64,min_data_in_leaf=120,
                    lambda_l2=14,min_gain_to_split=1.5,num_threads=2,verbosity=-1,deterministic=True,force_col_wise=True,seed=1213,boost_from_average=False),
                    lgb.Dataset(x,label=src[:,384].astype('i'),init_score=score),num_boost_round=76)
                m.save_model(str(h));sync()
            else:m=lgb.Booster(model_file=str(h))
            p=(dst[:,1]+.5)/512;y=dst[:,384]
            q=expit(logit(p)+m.predict(np.ascontiguousarray(dst[:,idx],dtype='f4'),num_threads=2,raw_score=True))
            saves=np.log2(np.where(y,q/p,(1-q)/(1-p)))
            for j,k in enumerate(labels):
                mask=dst[:,385]==j
                weight=5 if g in (12,13)else 2 if g in (10,7,16)else 1
                value=float(saves[mask].sum()*weight)
                joint.append(dict(model=name,group=g,case=k,samples=int(mask.sum()),bits=targets[k],nominal=value,pct=100*value/targets[k]))
            for f,x in zip(idx,m.feature_importance('gain')):
                if x>0:usage.append(dict(group=g,model=name,field=f,gain=float(x)))
            print(g,name,len(src),round(float(np.mean([r['pct']for r in joint if r['group']==g and r['model']==name])),6),flush=True)
            del m
    dump(out/'dev.csv',joint);dump(out/'usage.csv',usage);sync()
if __name__=='__main__':
    os.nice(8);compile_cpp('visit11')
    produce('fit',FITTING);produce('dev',DEV)
    test()
