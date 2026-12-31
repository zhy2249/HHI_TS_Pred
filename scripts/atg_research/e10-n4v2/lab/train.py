from params import *
import numpy as np
import lightgbm as gb
import gc,math
def setup():
 source=ix(read('samples'),'case','kind')
 rows0=read('samples');a={}
 for j in range(3):
  total=sum(int(r['kept'])for r in rows0 if int(r['kind'])==j)
  a[j]=np.memmap(models/f'in{j}',mode='w+',shape=(total,168),dtype='uint8')
 start=[0]*3;manifest=[]
 for k in dict.fromkeys(r['case']for r in rows0):
  f=traces/k/'n4.dat';assert k in bvi and k not in cat and sha(f)==source[k,'0']['hash']
  ar=np.fromfile(f,'u1').reshape(-1,168)
  assert np.all(ar[:,4]<=1) and np.all(ar[:,7]==((ar[:,3].astype(int)*256+ar[:,2])>>1))
  for j in range(3):
   r=source[k,str(j)]
   x=ar[ar[:,5]==j];n=len(x);t=int(r['events']);assert n==int(r['kept'])
   if not n:continue
   assert n<=8192 and t>=n
   b=start[j];e=b+n;start[j]=e;a[j][b:e]=x
   w=t/n*np.clip(math.sqrt(18000/t),.4,3.)
   manifest.append(dict(kind=j,case=k,role=role(k),cfg=r['cfg'],events=t,n=n,start=b,end=e,initial=w))
 for j in range(3):a[j].flush();assert len(a[j])==start[j]
 for role0 in ['fit','dev']:
  for c in ('LB','RA'):
   for j in range(3):
    group=[q for q in manifest if q['role']==role0 and q['kind']==j]
    sub=[q for q in group if q['cfg']==c]
    scale=.5*sum(x['n']for x in group)/sum(x['initial']*x['n']for x in sub)
    for r in sub:r['weight']=r['initial']*scale
 write(tables/'shards.csv',manifest)
 log('shards',start)
def bank(j):
 data=np.memmap(models/f'in{j}',mode='r',dtype='uint8').reshape(-1,168)
 y=data[:,4].copy().astype('float32');r=data[:,2].astype('int32')+data[:,3].astype('int32')*256
 assert np.max(r)<512 and np.all(data[:,5]==j)
 w=np.empty(len(data),dtype='float32');cut=0;last=0
 for row in read('shards'):
  if int(row['kind'])!=j:continue
  i,k=int(row['start']),int(row['end']);assert i==last
  w[i:k]=float(row['weight']);last=k
  if row['role']=='fit':cut=k
 assert last==len(data) and 0<cut<len(data)
 base=np.log((r+.5)/(511.5-r))
 return data[:,6:],y,w,base,cut
def pack(b,keys):
 arr=[];gain=cc.Counter();depth=0
 for tr in b.dump_model()['tree_info']:
  tree=[]
  def add(v,h):
   nonlocal depth
   depth=max(depth,h);i=len(tree);tree.append(None)
   if 'split_feature'not in v:
    leaf=round(v.get('leaf_value',0)*256/math.log(2))
    assert -32760<leaf<32760
    tree[i]=[-1,leaf,0];return
   j=keys[v['split_feature']];th=int(math.floor(v['threshold']));assert v['decision_type']=='<='and 0<=th<255
   gain[j,th]+=v['split_gain']
   add(v['left_child'],h+1);tree[i]=[j,th,len(tree)-i];add(v['right_child'],h+1)
  add(tr['tree_structure'],0)
  arr.append(tree)
 return arr,[[j,t,g]for (j,t),g in gain.most_common()],depth
def fit(j):
 x,y,w,base,cut=bank(j)
 val=slice(cut,None);n=len(y)
 params=dict(objective='binary',metric='binary_logloss',boost_from_average=False,verbosity=-1,num_threads=2,deterministic=True,force_col_wise=True,histogram_pool_size=112,seed=41704+j,max_bin=96,bin_construct_sample_cnt=160000,lambda_l2=16,min_data_in_leaf=96,min_gain_to_split=.8,learning_rate=.115,feature_fraction=.75,num_leaves=127,max_depth=-1)
 null=np.average(np.logaddexp(0,base[val])-y[val]*base[val],weights=w[val])
 for m in sorted(order(),key=lambda u: (j==0 and bool(u&4))):
  path=models/f'h{m}_{j}.json';start=time.time()
  if path.exists():continue
  if j==0 and m&4:
   record=rd(models/f'h{m-4}_{j}.json')if m!=4 else dict(n=0,fit=cut,dev=n-cut,gain=0.,depth=0,forest=[],candidates=[],trials=0)
   record.update(mask=m,axis=j,shared=(m-4 or -1))
   put(path,record);continue
  keys=col(m,j)
  def getrows(keys):return np.ascontiguousarray(x[:,keys].T,'f4').T
  v=getrows(keys)
  def ds(s):return gb.Dataset(v[s,:],label=y[s],weight=w[s],init_score=base[s],free_raw_data=True)
  t=ds(slice(0,cut));d=ds(val)
  h={}
  b=gb.train(params,t,num_boost_round=192,valid_sets=[d],callbacks=[gb.early_stopping(18,verbose=False,min_delta=1e-7),gb.record_evaluation(h)])
  loss=b.best_score['valid_0']['binary_logloss']
  num=b.best_iteration if null-loss>0 else 0
  delta=(null-loss)/math.log(2)
  proposal=pack(b,keys)[1]
  del t,d,b;gc.collect()
  if num:
   tr=ds(slice(None));a=gb.train(params,tr,num_boost_round=num)
   forest,_,depth=pack(a,keys)
   del a,tr
  else:forest=[];depth=0
  q=dict(mask=m,axis=j,n=len(forest),fit=cut,dev=n-cut,gain=delta,depth=depth,shared=0,trials=len(h['valid_0']['binary_logloss']),candidates=proposal[:256],forest=forest)
  put(path,q)
  del v;gc.collect()
  log('H',m,j,num,round(delta,6),round(time.time()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
 if sys.argv[1]=='setup':setup()
 else:fit(int(sys.argv[1]))
