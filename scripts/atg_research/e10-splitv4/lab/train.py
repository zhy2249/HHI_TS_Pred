from scope import *
import numpy as np
import lightgbm as gb
import gc,math
def bank(j):
 data=np.memmap(models/f'in{j}',mode='r',dtype='uint8').reshape(-1,228)
 y=data[:,1].copy().astype('float32');r=data[:,2].astype('int32')+data[:,3].astype('int32')*256
 assert np.max(r)<512 and np.all(data[:,4]<25)
 w=np.empty(len(data),dtype='float32');cut=0;last=0
 for row in read('shards'):
  if int(row['kind'])!=j:continue
  i,k=int(row['start']),int(row['end']);assert i==last
  w[i:k]=float(row['weight']);last=k
  if row['role']=='fit':cut=k
 assert last==len(data) and 0<cut<len(data)
 base=np.log((r+.5)/(511.5-r))
 return data[:,4:],y,w,base,cut,data[:,0]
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
def init():
 a=[r for r in rows(v3/'tables/shards.csv')if r['kind']=='0']
 assert len(a)==137
 out=models/'in0'
 with out.open('wb')as fp:
  for r in a:
   k=r['case'];f=traces/k/'split.dat';assert r['role']==role(k) and int(r['n'])*228==f.stat().st_size
   assert sha(f)==rd(f.parent/'ok.json')['digest']
   fp.write(f.read_bytes())
 write(tables/'shards.csv',a)
 cur=np.memmap(out,mode='r',dtype='u1').reshape(-1,228)
 old=np.memmap(v3/'models/in0',mode='r',dtype='u1').reshape(-1,132)
 assert len(cur)==999977 and np.array_equal(cur[:,:132],old)
 put(meta/'weights.lst',str(sum(int(t['n'])for t in a if t['role']=='fit'))+'\n'+''.join(f"{q['start']} {q['end']} {q['weight']}\n" for q in a))
 frozen=rd(v3/'metadata/frozen.json')['model']
 for b0 in [0,1,3,4]:
  m=base_mask(b0);h=v3/f'models/h{m}_0.json';assert sha(h)==frozen[h.name]
  q=rd(h);q.update(background=b0,extra=0,origin=h.name)
  put(models/f'h{b0}_0.json',q)
 for m in (31,11,3):
  for a0 in range(4):
   t=next(t for t in rows(v3/'tables/banks.csv') if int(t['mode'])==32+m and int(t['axis'])==a0)
   f=v3/'models'/t['model'];assert sha(f)==frozen[f.name]==t['digest']
   put(models/f'v{m}_{a0}.json',rd(f))
 log('sample equality',len(cur),sha(out),gb.__version__)
def fit(lane):
 j=0

 x,Y,W,raw,k0,avail=bank(j)
 params=dict(objective='binary',metric='binary_logloss',boost_from_average=False,verbosity=-1,num_threads=2,deterministic=True,force_col_wise=True,histogram_pool_size=112,seed=41704+j,max_bin=96,bin_construct_sample_cnt=160000,lambda_l2=16,min_data_in_leaf=96,min_gain_to_split=.8,learning_rate=.115,feature_fraction=.75,num_leaves=127,max_depth=-1)
 for b0,m in [x for x in jobs() if x[1]][lane::3]:
  path=models/f'h{b0}_{m}.json';start=time.time()
  if path.exists():continue
  sel=np.ones(len(Y),dtype=bool)
  cut=int(np.count_nonzero(sel[:k0]));val=slice(cut,None)
  y=Y[sel];w=W[sel];base=raw[sel];n=len(y)
  assert 0<cut<n
  null=np.average(np.logaddexp(0,base[val])-y[val]*base[val],weights=w[val])
  keys=fields(b0,m)
  v=np.empty((n,len(keys)),dtype='float32',order='F')
  for h0,i in enumerate(keys):v[:,h0]=x[:,i][sel]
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
  q=dict(background=b0,extra=m,origin='new',mask=m,axis=j,n=len(forest),fit=cut,dev=n-cut,gain=delta,depth=depth,shared=0,trials=len(h['valid_0']['binary_logloss']),candidates=proposal[:256],forest=forest)
  put(path,q)
  del v;gc.collect()
  log('H',b0,m,num,round(delta,6),round(time.time()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
 if sys.argv[1]=='setup':init()
 else:fit(int(sys.argv[1]))
