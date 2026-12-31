from four import *
from freeze4 import validate
import rd4
def guard():
 assert sha(dist/'scheme.json')=='620a807c5f58b3bcfe308f64e3e4badfe8ac58c4cb213393783a97c94bd503eb'
 a=json.loads((dist/'scheme.json').read_text())['files']
 for f,h in a.items():assert sha(root/f)==h,f
 assert len(co)==137 and len(set(x['seq']for x in co.values()))==29
 for split,n,src in [('train',77,19),('select',25,4),('check',35,6)]:
  v=[z for z in co.values()if z['part']==split]
  assert len(v)==n and len(set(x['seq']for x in v))==src
  validate(split)
 assert all(len(set(x['part']for x in v))==1 for v in by(co.values(),lambda z:z['seq']).values())
 assert len(take('verified'))==274
 b=take('path_counts')
 assert len(b)==102 and sum(int(z['n'])for z in b)==56183035 and sum(int(z['sites'])for z in b)==28856291
 assert all(z['sites']==z['ends'] for z in b)
 rice=take('rice1_train')+take('rice1_select')
 assert len(rice)==102 and all(not int(z['mismatch'])for z in rice)
 x=take('phase_audit')
 assert sum(int(z['n'])for z in x)==14748870
 a={z['i']:z for z in x}
 for s in take('sources_train')+take('sources_select'):
  assert s['src']==co[s['i']]['source']and s['frames']==co[s['i']]['frames']and a[s['i']]['n']==s['n']
 for v in take('traffic'):
  g=[t0 for t0 in take('verified')if t0['width']=='8'and t0['part']==v['part']and v['cfg']in (co[t0['i']]['cfg'],'all')]
  for k in ['n','active','skip','sites','repeat','writes','reads','ep']:assert int(v[k])==sum(int(q[k])for q in g)
  assert int(v['vector_before'])-int(v['vector_after'])==10*int(v['repeat'])
 print('Frozen map, 29 sources / 137 streams, 274 row comparisons, 102 sign input audits OK')
def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path3/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 out={(z['i'],z['width']):z['hash'] for z in take('verify_check')}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','R38'])
  assert d['P128']['rowhash']==out[i,'8'] and d['L128']['rowhash']==out[i,'4']
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsR38','R38')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsR38','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path3/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix4.json').read_text())
 assert matrix['inputs']==sha(root/'path3/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('P128','L128') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd4.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd4.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==8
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsR38','R38')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsR38'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')
if __name__=='__main__':guard();bvi();ctc();timing()

