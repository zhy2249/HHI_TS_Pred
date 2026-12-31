"""Diagnostic residual models. Use the deployed CP3 integer probability as the logit intercept."""
from foundation import *
sys.path.insert(0,str(r/'py'))
import numpy as np, lightgbm as lgb
from scipy.special import expit,logit
items=rows(result/'catalog.csv')
names='Split SplitType Skip MergeFlag MergeIdx InterTools IntraMode Motion RootCBF CBF Last Group Sig Level LFNST MTS Sign TS Filter Other'.split()
features=(r/'columns.txt').read_text().splitlines()
assert len(features)==len(set(features))
def sample(scope,g,maxn=None):
    meta=[(i,v)for i,v in enumerate(items)if v['scope']in scope]
    shape=len(features)+2
    files=[(i,r/'rich'/v['key']/f'{g}.u16')for i,v in meta]
    n=sum(f.stat().st_size//(shape*2)for _,f in files)
    inc=max(1,n/(maxn or n)) if n else 1
    data=np.empty((int(n/inc)+len(files)+1,shape),dtype=np.uint16);idx=np.empty(len(data),np.int16)
    j=0
    for i,path in files:
       nt=path.stat().st_size//(shape*2)
       if nt==0:continue
       u=np.memmap(path,mode='r',dtype=np.uint16,shape=(nt,shape))
       if inc>1:
          k=np.random.default_rng(91376+i).choice(nt,size=int(nt/inc),replace=False)
          k.sort()
          u=u[k]
       data[j:j+len(u)]=u;idx[j:j+len(u)]=i;j+=len(u)
    data=data[:j]
    return data[:,:-2],data[:,-1].astype(np.float64),logit((data[:,2]+.5)/512),idx[:j],data[:,-2]
def gains(y,base,pred):
   # Positive = smaller log loss. No substream bytes here.
   return (np.logaddexp(0.,base)-np.logaddexp(0.,base+pred)+y*pred)/np.log(2.)
def train(g,target):
    X,y,p0,_,_=sample(('fit','transfer'),g,1050000)
    k=names[g]
    opts=dict(objective='binary',learning_rate=0.115,num_leaves=28,max_depth=7,num_threads=4,verbosity=-1,max_bin=63,
              feature_fraction=0.84,min_data_in_leaf=160,lambda_l2=8.,min_gain_to_split=2.8,seed=917,force_col_wise=True,boost_from_average=False)
    if 'old' in sys.argv:opts['num_leaves']=10
    train=lgb.Dataset(np.ascontiguousarray(X,dtype=np.float32),label=y,init_score=p0)
    m=lgb.train(opts,train,num_boost_round=40)
    m.save_model(str(target/(k+'.txt')))
    imp=sorted(zip(m.feature_importance('gain'),features),reverse=True)
    print('fit',k,len(X), 'first',[(a,round(v))for v,a in imp[:6]],flush=True)
    test(g,target,m,('stability','main'))
def test(g,target,m=None,sets=('stability','main')):
    k=names[g]
    if m is None:m=lgb.Booster(model_file=str(target/(k+'.txt')))
    X,y,p0,idx,f=sample(sets,g)
    if not len(y):return
    data=[];pred=np.zeros(len(y))
    for h in (0,10,20,30):
        if h<m.num_trees():pred+=m.predict(np.ascontiguousarray(X,dtype=np.float32),start_iteration=h,num_iteration=10,raw_score=True,num_threads=3)
        gain=gains(y,p0,pred)
        for n in np.unique(idx):
            mask=idx==n;item=items[int(n)]
            data.append(dict(group=k,scope=item['scope'],case=item['key'],stage=h+10,n=int(mask.sum()),saved=gain[mask].sum(),first=gain[mask&(f==0)].sum()))
    save(target/(k+'.csv'),data)
    print('held',k,[[round(sum(a['saved']for a in data if a['scope']==s and a['stage']==step),1)for step in (10,20,30,40)]for s in sets],flush=True)
if __name__=='__main__':
    out=r/sys.argv[1];out.mkdir(exist_ok=True)
    for n in map(int,sys.argv[2].split(',')):
        train(n,out)

