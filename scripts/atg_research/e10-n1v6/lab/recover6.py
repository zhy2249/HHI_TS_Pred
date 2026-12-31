from learn6 import *
def verify():
 for t in read('areas'):
  k=t['case'];assert sha(traces/k/'area.dat')==t['sha']and sha(trace(k))==t['archive'],k
 for d in read('inputs'):
  f=models/(d['key']+'clip'+d['bank'])
  assert sha(f)==d['sha'],f
 for j in (0,1):
  for i in [100+m0 for m0 in strict]:
   f=meta/f't-{i}-{j}.json'
   if f.is_file():
    a=rd(f);assert a['teacher']==sha(models/('teacher'+key(i,j)))and a['thresholds']==sha(tables/f'splitsi{i}_{j}.csv')
 for f in (root/'work').glob('*/ok.json'):
  r=rd(f)['row'];assert sha(bankname(int(r['mode']),int(r['bank'])))==r['model']
 log('ready',len(read('areas')))
if __name__=='__main__':verify()
