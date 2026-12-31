"""A capacity diagnostic, not a deployable serial tree traversal."""
from learn import *
from forest import export
import time
def fit(g,target):
    key=names[g];f=target/(key+'.txt');log=target/(key+'.csv')
    if f.exists() and log.exists() and f.stat().st_size>0 and log.stat().st_size>0:
        assert lgb.Booster(model_file=str(f)).num_trees()>=1
        return
    X,y,L,_,_=sample(('fit','transfer'),g,2200000)
    n=len(X)
    par=dict(objective='binary',learning_rate=.10,num_leaves=46,max_depth=8,max_bin=95,
       num_threads=4,verbosity=-1,seed=917,feature_fraction=.77,force_col_wise=True,
       min_data_in_leaf=140,lambda_l2=11.,min_gain_to_split=3.7,boost_from_average=False)
    ds=lgb.Dataset(np.ascontiguousarray(X,dtype=np.float32),label=y,init_score=L)
    del X,y,L
    m=lgb.train(par,ds,num_boost_round=144)
    m.save_model(str(f))
    del ds
    X,y,p,idx,fr=sample(('stability','main'),g)
    X=np.ascontiguousarray(X,dtype=np.float32)
    pred=np.zeros(len(y));data=[]
    for j in range(0,144,36):
        if j<m.num_trees():pred+=m.predict(X,start_iteration=j,num_iteration=36,raw_score=True,num_threads=4)
        cost=gains(y,p,pred)
        for q in np.unique(idx):
            z=idx==q;v=items[q];data.append(dict(group=key,scope=v['scope'],case=v['key'],stage=j+36,n=int(z.sum()),saved=cost[z].sum(),first=cost[z&(fr==0)].sum()))
    save(log,data)
    for p in (log,f):
        with p.open('rb') as stream:os.fsync(stream.fileno())
    print(time.asctime(),key,n,m.num_trees(),[round(sum(a['saved']for a in data if a['stage']==h))for h in (36,72,108,144)],flush=True)
if __name__=='__main__':
    dst=r/'capacity';dst.mkdir(exist_ok=True)
    for i in [13,12,10,0,1,16,9,7,2,6,14,15,17,4,8,11,3,5,18,19]:fit(i,dst)
    export('capacity')

