"""Test the extra causal state under the original tree capacity on entirely separate application windows."""
from learn import *
import time,struct
landnames=(r/'land_names.txt').read_text().splitlines()
allnames=features+landnames
def design(scope,g,maxn=None):
    ss=[]
    for i,v in enumerate(items):
        if v['scope']not in scope:continue
        a=r/'rich'/v['key']/f'{g}.u16';b=r/'land'/v['key']/f'{g}.u16'
        n=a.stat().st_size//474
        assert n*474==a.stat().st_size and n*494==b.stat().st_size
        if n:ss.append((i,a,b,n))
    n=sum(x[3]for x in ss);ratio=min(1,(maxn or n)/n)
    X=np.empty((sum(int(z[3]*ratio)for z in ss),len(allnames)),dtype=np.float32)
    meta=np.empty((len(X),3),np.int32);j=0
    for i,f,p,size in ss:
        q=int(size*ratio)
        if not q:continue
        a=np.memmap(f,mode='r',dtype='<u2',shape=(size,237))
        b=np.memmap(p,mode='r',dtype='<u2',shape=(size,247))
        idx=np.random.default_rng(91376+i).choice(size,size=q,replace=False) if ratio<1. else np.arange(size)
        idx.sort()
        for begin in range(0,len(idx),32768):
            ids=idx[begin:begin+32768];step=slice(j,j+len(ids))
            c=a[ids];X[step,:235]=c[:,:235];X[step,235:]=b[ids]
            meta[step,:2]=c[:,235:];meta[step,2]=i
            j+=len(ids)
        del a,b
    assert j==len(X)
    return X,meta[:,1].astype(float),logit((X[:,2].astype(float)+.5)/512),meta[:,2],meta[:,0]
def fit(g,dst):
    name=names[g];model=dst/(name+'.txt');report=dst/(name+'.csv')
    if model.is_file()and report.is_file()and model.stat().st_size>0 and report.stat().st_size>0:
        old=lgb.Booster(model_file=str(model));assert len(rows(report))>0 and old.num_trees()
        print('reusing',name,flush=True);return
    X,y,P,_,_=design(['fit','transfer'],g,1250000 if g in (12,13) else 2200000)
    opts=dict(objective='binary',learning_rate=.10,num_leaves=46,max_depth=8,max_bin=95,num_threads=4,
       verbosity=-1,seed=917,feature_fraction=.77,force_col_wise=True,min_data_in_leaf=140,lambda_l2=11.,min_gain_to_split=3.7,boost_from_average=False)
    tr=lgb.Dataset(X,label=y,init_score=P,params=opts);tr.construct()
    del X,y,P
    booster=lgb.train(opts,tr,num_boost_round=144)
    del tr
    booster.save_model(str(model))
    X,y,P,ix,frame=design(['stability','main'],g)
    add=booster.predict(X,num_threads=4,raw_score=True)
    gain=gains(y,P,add)
    summary=[]
    for i in np.unique(ix):
        z=ix==i
        summary.append(dict(group=name,scope=items[i]['scope'],case=items[i]['key'],n=z.sum(),saved=gain[z].sum(),first=gain[z&(frame==0)].sum()))
    save(report,summary)
    for f in [model,report]:
        with f.open('rb')as fp:os.fsync(fp.fileno())
    extra=sorted([(v,k)for k,v in zip(landnames,booster.feature_importance('gain')[235:])],reverse=True)
    print(time.asctime(),name,[round(sum(z['saved']for z in summary if z['scope']==k))for k in ('stability','main')],[(k,round(v))for v,k in extra[:5]],flush=True)
if __name__=='__main__':
    dst=r/'ground';dst.mkdir(exist_ok=True)
    for g in [0,6,10,9,1,2,4,7,12,13,16,3,5,8,11,14,15,17,18,19]:fit(g,dst)

