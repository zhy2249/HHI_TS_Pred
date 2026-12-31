from sense import *
import numpy as np, lightgbm as gb,gc,math
banks=rows(tables/'features.csv');D=len(banks);assert D==462
src=[r['source']for r in banks]
conf=dict(objective='binary',metric='binary_logloss',boost_from_average=False,verbosity=-1,num_threads=4,deterministic=True,force_col_wise=True,histogram_pool_size=160,seed=165596,feature_pre_filter=True,max_bin=95,bin_construct_sample_cnt=160000,lambda_l2=16,min_data_in_leaf=96,min_gain_to_split=0.8,learning_rate=.115,feature_fraction=.68,num_leaves=127,max_depth=-1)
root0=root/'study';root0.mkdir(exist_ok=True)
def fold(j):
 vals=[r for r in rows(tables/'capture.csv')if int(r['bank'])==j and int(r['sample'])]
 vals.sort(key=lambda q:q['role']=='dev')
 n=sum(int(r['sample'])for r in vals);cut=sum(int(r['sample'])for r in vals if r['role']=='train')
 assert n>cut>0
 f=root0/f'input{j}.mm'
 v=np.memmap(f,dtype=np.float32,mode='w+',shape=(n,D))
 y=np.empty(n,dtype='float32');base=np.empty(n,dtype='float64');w=np.empty(n,dtype='float64');rc=np.empty(n,dtype=np.uint8)
 i=0
 for q in vals:
  data=root/'data'/q['case']/(str(j)+'.z')
  assert sha(data)==q['feature_hash']
  x=np.frombuffer(zlib.decompress(data.read_bytes()),dtype='<u2').reshape(-1,D+2)
  k=len(x);assert k==int(q['sample'])and np.max(x[:,0])<=511 and np.max(x[:,1])<=1
  assert np.all(x[:,0]==x[:,3])
  sl=slice(i,i+k);v[sl]=x[:,2:];y[sl]=x[:,1]
  base[sl]=np.log((x[:,0]+.5)/(511.5-x[:,0]))
  pop=int(q['events']);w[sl]=pop/k*np.clip(math.sqrt(18000/pop),.4,3.)
  rc[sl]=int(q['cfg']=='RA');i+=k
 v.flush();assert i==n
 for sl in (slice(0,cut),slice(cut,n)):
  for c in (0,1):
   h=rc[sl]==c;w[sl][h]*=len(h)*.5/w[sl][h].sum()
 log('loaded',j,n,cut)
 return f,v,y,base,w,rc,cut
def loss(s,y,w):return float(np.average(np.logaddexp(0,s)-y*s,weights=w))
def leafpack(tree,keys,rows0,weight=1.):
 k=len(rows0);rows0.append(None)
 if 'split_feature'not in tree:
  val=int(np.rint(tree.get('leaf_value',0)*weight*256/math.log(2)))
  assert -32760<val<32760
  rows0[k]=[-1,val,0];return
 assert tree['decision_type']=='<='
 idx=keys[tree['split_feature']]
 limit=int(np.floor(tree['threshold']))
 assert 0<=limit<65536
 leafpack(tree['left_child'],keys,rows0,weight)
 rows0[k]=[idx,limit,len(rows0)-k]
 leafpack(tree['right_child'],keys,rows0,weight)
def encode(b,keys,k):
 ar=[];used=cc.Counter();deep=0
 for t in b.dump_model(num_iteration=k)['tree_info']:
  nodes=[];leafpack(t['tree_structure'],keys,nodes)
  def dx(i):
   a,cut,n=nodes[i]
   if a<0:return 0
   used[a]+=1
   return 1+max(dx(i+1),dx(i+n))
  deep=max(deep,dx(0));ar.append(nodes)
 return dict(n=len(ar),storage=sum(map(len,ar))*6+4*len(ar),used=sorted(used),depth=deep,operations=sum(used.values()),forest=ar)
def params(seed,lite=False):
 z=conf.copy();z['seed']+=seed
 if lite:z.update(learning_rate=.265,num_leaves=16,max_depth=4,feature_fraction=.9,lambda_l2=9,min_data_in_leaf=72,min_gain_to_split=1.5)
 return z
def train(j):
 dr=root0/str(j);dr.mkdir(exist_ok=True);stamp=dr/'freeze.json'
 if stamp.exists():return
 f,x,y,base,w,rc,cut=fold(j);n=len(y)
 tr=slice(0,cut);dv=slice(cut,n)
 baseLoss=loss(base[dv],y[dv],w[dv])
 def build(X,sl):
  return gb.Dataset(X[sl],label=y[sl],init_score=base[sl],weight=w[sl],free_raw_data=True)
 def feature_view(keys):
  if len(keys)==D:return x
  import mmap
  v=np.empty((n,len(keys)),dtype=np.float32,order="C")
  for i in range(0,n,8192):v[i:i+8192]=x[i:i+8192,keys]
  x._mmap.madvise(mmap.MADV_DONTNEED)
  return v
 def learn_full(keys,which):
  log('open',j,which,len(keys))
  arr=feature_view(keys);ds=build(arr,tr);vl=build(arr,dv)
  param=params(j)
  h={};keep=192
  while True:
   b=gb.train(param,ds,num_boost_round=keep,valid_sets=[vl],callbacks=[gb.early_stopping(20,verbose=False,min_delta=1e-7),gb.record_evaluation(h)])
   best=b.best_iteration
   if best+20<keep:break
   keep*=2;log('increase',keep)
  val=b.best_score['valid_0']['binary_logloss']
  devgain=(baseLoss-val)/math.log(2)
  assert best>0
  scores=b.predict(arr[dv],raw_score=True,num_threads=4)
  assert abs(loss(base[dv]+scores,y[dv],w[dv])-val)<3e-6
  gains={i:float(q)for i,q in zip(keys,b.feature_importance(importance_type='gain'))if q>0}
  v=encode(b,keys,best)
  rec=dict(bank=j,version=which,features=len(keys),chosen=best,dev_gain=devgain,dev_loss=val,base_loss=baseLoss,tr=cut,dv=n-cut,explored=len(h['valid_0']['binary_logloss']),dev_bytes=v['storage'])
  log('held',j,which,rec)
  del ds,vl,b,scores;gc.collect()
  return rec,gains
 allowed={'full':list(range(D)),'local':[i for i,s in enumerate(src) if not set(s)&set('VRMXG')]}
 rec1,gain1=learn_full(allowed['full'],'R2')
 rec2,gain2=learn_full(allowed['local'],'NT')
 put(dr/'open.json',[rec1,rec2]);put(dr/'gain.json',[gain1,gain2])
 # Rank observations on the training split, not on the C/E sample.
 rank=sorted(range(3,D),key=lambda i:-(gain1.get(i,0)/max(1,sum(gain1.values()))+gain2.get(i,0)/max(1,sum(gain2.values()))))
 short={};summ=[]
 for role,exclude in [('intrinsic','SFVRMXG'),('local','VRMXG'),('pixel','RMX'),('warp','R'),('all','')]:
  keys=[0,1,2]+[i for i in rank if not set(src[i])&set(exclude)and i in (gain1.keys()|gain2.keys())][:53]
  if keys in short.values():continue
  short[role]=keys;arr=feature_view(keys)
  ds=build(arr,tr);b=gb.train(params(j,True),ds,num_boost_round=24)
  for k in (4,8,12,16,24):
   if k>b.num_trees():continue
   r=encode(b,keys,k);score=b.predict(arr[dv],raw_score=True,num_iteration=k,num_threads=4)
   test=base[dv]+score;gain=(baseLoss-loss(test,y[dv],w[dv]))/math.log(2)
   parts=[]
   for cf0 in [0,1]:
    z=rc[dv]==cf0;parts.append((loss(base[dv][z],y[dv][z],w[dv][z])-loss(test[z],y[dv][z],w[dv][z]))/math.log(2))
   summ.append(dict(bank=j,source=role,rounds=k,keys=len(keys),dev_gain=gain,LB=parts[0],RA=parts[1],dev_bytes=r['storage']))
  del b,ds,arr;gc.collect()
 assert summ
 # Resource selection: first protect shared validation performance, then minimise new information dependencies and work.
 best=max(r['dev_gain']for r in summ)
 valid=[r for r in summ if r['dev_gain']>=.95*best and min(r['LB'],r['RA'])>=-0.0001]
 if not valid:valid=[max(summ,key=lambda r:r['dev_gain'])]
 select=min(valid,key=lambda r:(list(short).index(r['source']),r['rounds'],r['dev_bytes']))
 if best<=0:select=dict(select,rounds=0,source='intrinsic',dev_gain=0,dev_bytes=0)
 put(dr/'select.json',select);write(dr/'trade.csv',summ);log('selected',j,select)
 # Refit with all 137 training sources, same hyperparameters and schedule.
 for cf0 in [0,1]:
  t=rc==cf0
  w[t]*=.5*n/w[t].sum()
 frozen={}
 for which,keys,k in [('R2',allowed['full'],rec1['chosen']),('NT',allowed['local'],rec2['chosen']),('R3',short[select['source']],select['rounds'])]:
  if not k:
   res=dict(n=0,depth=0,storage=0,operations=0,used=[],forest=[])
  else:
   arr=feature_view(keys);ds=build(arr,slice(0,n));b=gb.train(params(j,which=='R3'),ds,num_boost_round=k)
   res=encode(b,keys,k);del b,ds,arr;gc.collect()
  res['bank']=j;res['variant']=which;res['trained']=n;res['allowed']=keys
  target=dr/(which+'.json');put(target,res);frozen[which]=sha(target)
  log('refit',j,which,k,res['storage'],len(res['used']))
 del x;gc.collect();f.unlink();put(stamp,frozen)
if __name__=='__main__':
 while not(tables/'capture.csv').exists():time.sleep(2)
 for j in ([int(sys.argv[1])]if len(sys.argv)>1 else (3,4,5,8,9,10,2,11,12,13,6,7,0,1)):
  train(j)
 log('complete')
