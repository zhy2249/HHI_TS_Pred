from thirteen import *
import seal13,rd13,fees13,audit13
take=tab13;dist=pub13;tb=tb13
def guards():
 assert sha(pub13/'frozen.json')=='68dd6c0d919abf06143623a558632c251f259cd35ef833ee059eedc3db44c13c'
 seal13.freeze()
 assert not ({u['source'] for u in take('panel')}&{u['source'] for u in co.values()})
 assert len(take('bound'))==225
 for part in ['train','select']:
  seen={v['i']:v for v in tab12('verified_'+part)if v['label']=='Axis8'}
  for v in take('probe_'+part):
   assert v['digest']==seen[v['i']]['inner']and int(v['n'])==int(co[v['i']]['regular'])
 for tag in ['ctc','check']:
  v=take('sites_'+tag);assert len(v)==(132 if tag=='ctc'else 105)
  for r in v:
   assert 0<=int(r['changed'])<=int(r['regular'])<=int(r['n'])
 for j in [3,13]:
  z=(work13/f'atom{j}.dat').read_bytes()
  i=0 if j==3 else 518
  assert len(z)==3410+i and not any(z[i+1362:i+1370])
 print('input split, projected rows and code lengths OK')
def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path12/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Axis8'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsAxis8','Axis8')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsAxis8','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path12/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix13.json').read_text())
 assert matrix['inputs']==sha(root/'path12/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('PrismS','PrismH') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd13.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd13.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==19
 print('CTC records checked, 198 direct BD curves and 792 single QP substitutions recomputed')
def timing():
 s=take('times');u=take('time_points');c=take('ctc')
 assert len(u)==30 and len(s)==180 and sum(int(v['checked'])for v in s)==5850
 for z in u:
  part=[v for v in s if v['cid']==z['cid']and v['label']==z['label']and v['cycle']!='0']
  ref,=[r for r in c if r['cid']==z['cid'] and r['label']==z['label']]
  assert all(v['stream']==ref['stream']and v['app']==ref['decoder']and v['core']==('2'if z['cfg']=='LB'else '6')for v in part)
  assert sorted(int(v['order'])for v in part)==list(range(5))
  assert abs(median(float(v['cpu'])for v in part)-float(z['seconds']))<1e-9
  for key,base in [('timepct','Current'),('vs567','567'),('vsAxis8','Axis8')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsAxis8'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')

if __name__=='__main__':
 guards();bvi();ctc();fees13.run(False)
 if 'no-time' not in sys.argv:timing();audit13.calc(False)

