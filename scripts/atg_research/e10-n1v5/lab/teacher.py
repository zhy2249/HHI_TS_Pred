from env5 import *
import numpy as np,lightgbm as gb, math,gc
fields0=read('fields')
D=len(fields0)+1
def prepare():
 prior=ix(read('capture'),'case')
 rows0=[];arr=sorted(ids,key=lambda k:role(k)=='dev')
 for g in (0,1):
  start=0
  with (models/f'data{g}').open('wb')as out:
   for k in arr:
    a=prior[k,];u=traces/k/'n1v5.dat'
    assert sha(u)==a['trace']
    x=np.memmap(u,mode='r',dtype='<u2').reshape(-1,D)
    idx=np.flatnonzero((x[:,1]>=10)==g)
    n=len(idx);assert n==int(a[['split','type'][g]])and n
    seed=int.from_bytes(hashlib.sha256(f'v5-{k}-{g}'.encode()).digest()[:8],'little')
    if n>24576:idx=np.sort(np.random.default_rng(seed).choice(idx,24576,replace=False))
    size=len(idx);x[idx].tofile(out)
    rows0.append(dict(bank=g,case=k,cfg=a['cfg'],role=a['role'],first=start,n=size,total=n,seed=seed,weight=n/size*min(3.,max(.4,math.sqrt(18000/n)))))
    start+=size
  for role0 in ['fit','dev']:
   v=[t for t in rows0 if t['bank']==g and t['role']==role0]
   for c in cfgs:
    subset=[q for q in v if q['cfg']==c]
    scale=sum(r['n']for r in v)*.5/sum(r['n']*r['weight']for r in subset)
    for r in subset:r['weight']*=scale
  log(g,start)
 write(tables/'shards.csv',rows0)
def load(g):
 X=np.memmap(models/f'data{g}',mode='r',dtype='<u2').reshape(-1,D)
 w=np.zeros(len(X),dtype='f4')
 for t in read('shards'):
  if int(t['bank'])!=g:continue
  start=int(t['first']);end=start+int(t['n'])
  w[start:end]=float(t['weight'])
  if t['role']=='fit':cut=end
 assert min(w)>0 and end==len(X)
 return X,w,cut
def train(g):
 X,w,n=load(g);y=X[:,0].astype('float32')
 r=X[:,2].astype('float64')
 base=np.log((r+.5)/(511.5-r))
 w.tofile(models/f'w{g}')
 (models/f'n{g}').write_text(f'{n} {len(X)} {D}\n')
 def ds(a,b):
  v=np.asfortranarray(X[a:b,1:],dtype='float32')
  return gb.Dataset(v,label=y[a:b],weight=w[a:b],init_score=base[a:b],free_raw_data=True)
 conf=dict(objective='binary',metric='binary_logloss',boost_from_average=False,verbosity=-1,num_threads=4,deterministic=True,force_col_wise=True,histogram_pool_size=128,seed=417205+g,max_bin=126,bin_construct_sample_cnt=230000,lambda_l2=13,min_data_in_leaf=125,min_gain_to_split=.8,learning_rate=.107,feature_fraction=.75,num_leaves=127)
 log('begin',g,n,len(X))
 d=ds(0,n);v=ds(n,len(X));h={}
 b=gb.train(conf,d,num_boost_round=208,valid_sets=[v],callbacks=[gb.early_stopping(18,verbose=False,min_delta=1e-7),gb.record_evaluation(h),gb.log_evaluation(35)])
 nb=b.best_iteration;null=np.average(np.logaddexp(0.,base[n:])-base[n:]*y[n:],weights=w[n:])
 gain=(null-b.best_score['valid_0']['binary_logloss'])/math.log(2)
 gainmap=cc.Counter()
 def cuts(t):
  if 'split_feature'in t:
   assert t['decision_type']=='<='
   j=t['split_feature'];u=int(math.floor(t['threshold']));assert 0<=u<65536
   gainmap[j,u]+=t['split_gain']
   cuts(t['left_child']);cuts(t['right_child'])
 for t in b.dump_model()['tree_info']:cuts(t['tree_structure'])
 rec=[dict(bank=g,field=int(fields0[j]['field']),group=fields0[j]['group'],col=j,cut=u,gain=v0)for(j,u),v0 in gainmap.most_common()]
 write(tables/f'splits{g}.csv',rec)
 def predict(b,tag):
  res=np.empty(len(X),dtype='f4')
  for i in range(0,len(X),100000):
   end=min(i+100000,len(X))
   d0=b.predict(X[i:end,1:].astype('float32'),raw_score=True,num_threads=4)
   res[i:end]=1/(1+np.exp(-base[i:end]-d0))
  res.tofile(models/f'{tag}{g}')
 predict(b,'teacher');log('stop',g,gain,nb,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 del d,v,b;gc.collect()
 all0=ds(0,len(X));b=gb.train(conf,all0,num_boost_round=nb)
 predict(b,'finalteacher')
 put(meta/f'teacher{g}.json',dict(id=g,rounds=nb,dev=gain,cut=n,n=len(X),params=conf,logloss=h['valid_0']['binary_logloss'],sha=sha(models/f'finalteacher{g}'),initial=sha(models/f'teacher{g}'),peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
 log('done',g,nb,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else: train(int(sys.argv[1]))
