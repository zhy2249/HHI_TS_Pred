from ten import *
import bounds10,freeze10,summary10,rd10,audit10,measure10,proofmath10
take=tab10;dist=pub10;tb=tb10
def guards():
 z=pub10/'frozen.json'
 assert sha(z)=='caaaec6c6bcfbe848875dbc9d89af3d7d91271776716a20d6aa541aa3446f013'
 freeze10.seal()
 freeze10.match('check')
 for d in tab10('bounds'):
  v=bounds10.bound(d['model']);assert all(str(v[k])==b for k,b in d.items())
 byid={(v['i'],v['label']):v for v in tab10('bvi_bits')}
 for v in tab10('verified_check'):
  q=byid[v['i'],v['label']]
  assert q['rowhash']==v['digest']and abs(float(v['cost'])-float(q['nominal']))<1e-4
 for r in tab10('metric_loss'):assert sha(work10/(r['label']+'.dat'))==r['sha']
 for part in ('train','select','check'):
  v=tab10('verified_'+part)
  assert all(r['frames']==co[r['i']]['frames'] and int(r['n'])==sum(int(co[r['i']][j])for j in ('regular','ep'))for r in v)
 for groups,name in [(['charge_-1_6','charge_4_6'],'a6'),(['charge_-1_4'],'e4'),(['charge_0_8','charge_0_11'],'more'),(['scaled_0_8','scaled_0_11','scaled_0_12'],'sc'),(['fresh_0_8','fresh_0_13'],'fr'),(['packed'],'pack')]:
  a=sum([take(t)for t in groups],[])
  ref={(r['i'],r['label']):float(r['cost'])for r in take('base_select')}
  for row in a:
   i=row['i'];r=co[i];row.update(seq=r['seq'],cfg=r['cfg'])
   assert r['part']=='select'
   for k,t0 in [('bits','Flow8'),('tiny','Flow4')]:assert abs(ref[i,t0]-float(row['cost'])-float(row[k]))<1.e-3
   for col in ['bits','control','coeff','ep','tiny']:row[col]=100*float(row[col])/int(r['bits'])
  for x,y in zip(take('int_grade'+name),report(a,['bits','control','coeff','ep','tiny'],['model']),strict=True):
   assert (x['model'],x['cfg'])==(y['model'],y['cfg']) and all(abs(float(x[k])-y[k])<1.e-9 for k in ('bits','control','coeff','ep','tiny'))
 summary10.summary(False)
 proofmath10.proof()
def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path9/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Flow8'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsFlow8','Flow8')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsFlow8','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path9/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix10.json').read_text())
 assert matrix['inputs']==sha(root/'path9/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Scale4','Scale8') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd10.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd10.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==13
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsFlow8','Flow8')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsFlow8'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')

if __name__=='__main__':
 guards();bvi();ctc();measure10.compute(False)
 if 'no-time' not in sys.argv:timing();audit10.calc(False)

