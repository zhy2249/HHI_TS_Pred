from learn6 import *
import numpy as np,lightgbm as gb, math,gc
def separate(i,g):
 z=key(i,g); assert i>=100
 t=rd(v5/f'metadata/teacher{g}.json')
 cols=[int(x['col'])for x in fields if enabled(i,x)]
 n=t['n'];cut=t['cut']; n0=f'clip{g}'
 for a in ('data','n','w'):
  if not(models/(a+z)).exists():os.link(models/(a+n0),models/(a+z))
 stamp=meta/f't-{i}-{g}.json';f=models/('teacher'+z)
 if not stamp.is_file():
  X=np.memmap(models/('data'+z),mode='r',dtype='<u2').reshape(-1,D)
  y=X[:,0].astype('float32')
  assert len(X)==n
  r=X[:,2].astype('float64')
  base=np.log((r+.5)/(511.5-r));w=np.fromfile(v5/'models'/f'w{g}',dtype='f4')
  conf=t['params'].copy();conf['num_threads']=3
  def mat(a,b):
   x=np.empty((b-a,len(cols)),dtype='f4',order='F')
   for j in range(a,b,65536):
    k=min(j+65536,b)
    x[j-a:k-a,:]=X[j:k,1:][:,cols]
   return x
  def ds(a,b):return gb.Dataset(mat(a,b),label=y[a:b],weight=w[a:b],init_score=base[a:b],free_raw_data=True)
  start=time.time();tr=ds(0,cut);dev0=ds(cut,n)
  log('start',i,g,len(cols))
  model=gb.train(conf,tr,num_boost_round=208,valid_sets=[dev0],callbacks=[gb.early_stopping(18,verbose=False,min_delta=1.e-7)])
  keys=cc.Counter()
  def expand(t):
   if 'split_feature'in t:
    j=cols[t['split_feature']];k=int(math.floor(t['threshold']))
    assert 0<=k<65536
    keys[j,k]+=t['split_gain']
    expand(t['left_child']);expand(t['right_child'])
  for tree in model.dump_model()['tree_info']:expand(tree['tree_structure'])
  cuts=[dict(bank=g,field=fields[j]['field'],group=fields[j]['group'],col=j,cut=k,gain=u) for (j,k),u in keys.most_common()]
  write(tables/f'splitsi{i}_{g}.csv',cuts)
  result=np.empty(n,dtype='f4')
  for j in range(0,n,65536):
   k=min(j+65536,n)
   v=model.predict(mat(j,k),raw_score=True,num_threads=3)
   result[j:k]=1/(1+np.exp(-v-base[j:k]))
  result.tofile(f)
  null=np.average(np.logaddexp(0,base[cut:])-base[cut:]*y[cut:],weights=w[cut:])
  value=(null-model.best_score['valid_0']['binary_logloss'])/math.log(2)
  put(stamp,dict(mode=i,mask=mask(i),version=name(i),bank=g,fields=len(cols),steps=model.best_iteration,keys=len(cuts),gain=value,fit=cut,dev=n-cut,teacher=sha(f),thresholds=sha(tables/f'splitsi{i}_{g}.csv'),peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cpu=round(time.process_time(),2)))
  log('trained',i,g,model.best_iteration,value,time.time()-start)
 assert sha(f)==rd(stamp)['teacher']
 reuse(models/('finalteacher'+z),f) # mixture coefficient is 0 in the final score fit.
def worker(g):
 for m0 in strict:
  i=100+m0
  if (root/'work'/f'{i}_{g}/ok.json').exists():continue
  path=root/'work'/f'teacher-{i}-{g}'
  run([sys.executable,'-Bu',lab/'strict6.py','one',i,g],path,'teacher')
  log('teacher ok',i,g)
  fit(i,g)
 log('done',g)
if __name__=='__main__':
 if sys.argv[1]=='one':separate(int(sys.argv[2]),int(sys.argv[3]))
 else:worker(int(sys.argv[1]))
