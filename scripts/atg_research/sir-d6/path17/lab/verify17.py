from seventeen import *
import seal17,rd17,report17,cost17
take=tab17;dist=pub17;tb=tb17
def guards():
 assert sha(dist/'frozen.json')=='2b41b90fbd86f18d6aabe644fd3538fefe8a6be3217d3780d32d59b1ab505e14'
 seal17.seal();cost17.assess(False)
 assert not ({u['source']for u in take('panel')}&{u['source']for u in co.values()})
 assert len(take('bd'))==275 and len(take('qp'))==1100
 for part in ['train','select']:
  for k in ('17a','17r','19a'):
   a=take('base_'+part+k)
   assert all(co[r['i']]['part']==part for r in a)
 print('fit and development separation, hashes and lookup forms OK')
def bvi():
 x=take('bvi_bits');assert len(x)==210
 old={(r['i'],r['label']):r for r in read(root/'path16/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==6
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Sum384'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsSum384','Sum384')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsSum384','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 210 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path16/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==352
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix17.json').read_text())
 assert matrix['inputs']==sha(root/'path16/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Lean17','Pair17','One17') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==11392
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd17.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd17.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==31
 print('CTC records checked, 275 direct BD curves and 1100 single QP substitutions recomputed')
def timing():
 s=take('times');u=take('time_points');c=take('ctc')
 assert len(u)==36 and len(s)==252 and sum(int(v['checked'])for v in s)==8190
 for z in u:
  part=[v for v in s if v['cid']==z['cid']and v['label']==z['label']and v['cycle']!='0']
  ref,=[r for r in c if r['cid']==z['cid'] and r['label']==z['label']]
  assert all(v['stream']==ref['stream']and v['app']==ref['decoder']and v['core']==('2'if z['cfg']=='LB'else '6')for v in part)
  assert sorted(int(v['order'])for v in part)==list(range(6))
  assert abs(median(float(v['cpu'])for v in part)-float(z['seconds']))<1e-9
  for key,base in [('timepct','Current'),('vs567','567'),('vsSum384','Sum384')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsSum384'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('252 CPU records, 36 medians and timing ratios recomputed')

if __name__=='__main__':
 guards();bvi();ctc();report17.run(False)
 if 'no-time' not in sys.argv:timing();report17.cost(False)

