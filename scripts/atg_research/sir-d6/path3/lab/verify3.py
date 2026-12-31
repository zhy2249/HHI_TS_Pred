from proj import *
import rd3
def manifest():
 assert sha(dist/'pair.json')=='750e26d21fd66e0c733dfbc2f591d7b0b959821c2c715b69aaa445e337eac238'
 for name,key in [('pair','files'),('calibrate-r2','hashes'),('calibrate','hashes')]:
  for k,dg in json.loads((dist/(name+'.json')).read_text())[key].items():
   f=root/k
   if name=='calibrate'and k=='path3/lab/units.hpp':f=wk/'before/units.hpp'
   assert sha(f)==dg,f
 assert len(co)==137
 for k,n,seq in [('train',77,19),('select',25,4),('check',35,6)]:
  a=[v for v in co.values()if v['part']==k]
  assert len(a)==n and len(set(v['seq']for v in a))==seq
  assert take('ticks_'+k)==take('shift_'+k)
 assert all(len({r['part'] for r in z})==1 for z in by(co.values(),lambda v:v['seq']).values())
 assert len(set(r['source']for r in co.values())&set(r['source']for r in take('panel')))==0
 print('137 BVI input identities, fit split and model manifests verified')
def bvi():
 a=take('scalar');points=take('lift_select_points')+take('final_check_points')
 lookup={(v['i'],v['key'],v['scope']):v['digest'] for v in points}
 for z in a:
  pair=('Profile8','3')if z['label']=='R38'else('Profile4','2')
  assert lookup[(z['i'],)+pair]==z['digest']
 assert len(a)==len(set((q['i'],q['label']) for q in a))==120
 assert sum(int(q['events'])for q in a)==2*121354896
 stats=take('bvi_bits')
 assert len(stats)==245
 keys={v['i']:int(v['bits'])for v in read(root/'path2/tables/arithmetic.csv')if v['label']=='A4'}
 for i,recs in by(stats,lambda z:z['i']).items():
  group={v['label']:v for v in recs};assert len(group)==7 and co[i]['part']=='check'
  assert group['Current']['digest']==co[i]['source']and group['Current']['bits']==co[i]['bits']
  for s in recs:
   den=int(co[i]['bits'])
   assert all(abs(float(s[q])-100*(int(group[l]['bits'])-int(s['bits']))/den)<1e-9 for q,l in [('total','Current'),('vs567','567'),('vsFlux','Flux8')])
   assert abs(float(s['vsA4'])-100*(keys[i]-int(s['bits']))/den)<1e-9
   assert abs(float(s['ideal'])-100*(float(group['Flux8']['nominal'])-float(s['nominal']))/den)<1e-9
   if s['label']in ['R10','R38','Write8','Cal38']:
    pair={'R10':('Profile4','2'),'R38':('Profile8','3'),'Write8':('Profile8','1'),'Cal38':('Base8','3')}[s['label']]
    assert lookup[(i,)+pair]==s['rowhash']
 fields=['total','vs567','vsFlux','ideal','vsA4']
 for a,b in zip(take('bvi_charges'),report(stats,fields,['label']),strict=True):
  assert a['cfg']==b['cfg']and a['label']==b['label']and all(abs(float(a[f])-b[f])<1e-10 for f in fields)
 print('BVI 120 scalar/AVX row hashes matched, 245 arithmetic records checked')
def ctc():
 a=take('ctc');old=read(root/'path2/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==264
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix3.json').read_text())
 assert matrix['inputs']==sha(root/'path2/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('R38','R10') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==8544
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd3.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd3.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==7
 print('CTC records checked, 165 direct BD curves and 660 single QP substitutions recomputed')
def timing():
 s=take('times');u=take('time_points');c=take('ctc')
 assert len(u)==30 and len(s)==180 and sum(int(v['checked'])for v in s)==5850
 for z in u:
  part=[v for v in s if v['cid']==z['cid']and v['label']==z['label']and v['cycle']!='0']
  ref,=[r for r in c if r['cid']==z['cid'] and r['label']==z['label']]
  assert all(v['stream']==ref['stream']and v['app']==ref['decoder']and v['core']==('2'if z['cfg']=='LB'else '6')for v in part)
  assert sorted(int(v['order'])for v in part)==list(range(5))
  assert abs(median(float(v['cpu'])for v in part)-float(z['seconds']))<1e-9
  for key,base in [('timepct','Current'),('vs567','567'),('vsFlux','Flux8')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsFlux'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')
if __name__=='__main__':manifest();bvi();ctc();timing()

