from five import *
import rd5, robust5, lemma, ctx_summary
from seal5 import compare
def guard():
 stamp=dist/'frozen.json';assert sha(stamp)=='ecacb093fd82300d51c2fe5f0281de50d1aac2928c9f2015a07a9fe554e9b281'
 assert sha(stamp)==json.loads((dist/'matrix5.json').read_text())['pair']
 for k,h in json.loads(stamp.read_text())['files'].items():assert sha(root/k)==h,(k,h)
 assert take('Htrain16')==take('Ntrain16')==read(root/'path3/tables/Jtrain16.csv')
 assert len(co)==137 and len(set(x['seq']for x in co.values()))==29
 for group in by(co.values(),lambda x:x['seq']).values():assert len({v['part']for v in group})==1
 assert not {x['source']for x in co.values()}&{x['source']for x in take('panel')}
 stamp=json.loads((dist/'matrix5.json').read_text())
 for part,n,m in [('train',77,19),('select',25,4),('check',35,6)]:
  a=take('nodes_'+part)
  assert len(a)==len(set(x['i']for x in a))==n
  assert len({co[x['i']]['seq']for x in a})==m
  for x in a:
   v=co[x['i']];assert v['part']==part and x['src']==v['source'] and v['frames']==x['frames']
   assert int(x['events'])==int(v['regular'])+int(v['ep']) and x['app']==stamp['node_reader']
  if part!='train':compare(part)
  if part!='check':
   z={q['i']:q['hash']for q in read(root/('path4/tables/verify_'+part+'.csv'))if q['width']=='8'}
   assert all(z[x['i']]==x['digest']for x in take('track_'+part))
   for x in take('observe_'+part):assert x['missing']==x['mode_mismatch']=='0'and x['src']==co[x['i']]['source']
 fix=take('restored');assert len(fix)==12
 assert sum(int(x['frames'])for x in take('observed'))==3110
 assert sum(int(x['events'])for x in take('observed'))==222127432
 for r in fix:
  u,=[z for z in take('observed')if z['i']==r['i']]
  assert r['original']==u['log']and r['node']==u['node'] and r['recapture']==u['updated_log']
 scores={k:min(float(r['extra'])for r in a) for k,a in by([v for v in take('selection')if v['family']=='H'and v['width']=='8'],lambda q:q['mode']).items()}
 assert max(scores,key=scores.get)=='2_3'
 print('Freeze, 137 BVI streams, 102 auxiliary logs, two 60-stream scalar checks OK')
def credit():
 figs=take('confirm');assert len(figs)==220
 c={(x['cid'],x['label']):x for x in take('ctc')}
 keys=['Current','567','P128','C8','C4']
 d=by(take('cost'),lambda z:z['cid']);assert len(d)==44
 for v in figs:
  tag=keys[int(v['model'])];u=c[v['cid'],tag];pt=d[v['cid']]
  assert len(pt)==76 and v['payload']==u['payload']and v['order']==u['order']
  assert abs(sum(float(q[tag])for q in pt)-float(v['wide']))<.00000005
  assert v['ordered']==u['nominal']
 for v in take('cost_points'):
  i=v['cid'];x=c[i,'P128'];y=c[i,'C8'];den=int(c[i,'Current']['bits'])
  for k,f in [('gain','nominal'),('actual','bits'),('payload','payload')]:
   assert abs(100*(float(x[f])-float(y[f]))/den-float(v[k]))<1.e-7
  assert abs(float(v['gain'])-float(v['initial'])-float(v['later']))<1.e-8
 print('Event charges, probability row digests, integer payloads and actual differences OK')

def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path4/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 out={(z['i'],z['width']):z['identity'] for z in take('match_check')}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','P128'])
  assert d['C8']['rowhash']==out[i,'8'] and d['C4']['rowhash']==out[i,'4']
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsP128','P128')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsP128','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path4/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix5.json').read_text())
 assert matrix['inputs']==sha(root/'path4/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('C8','C4') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd5.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd5.components:assert abs(float(u[k])-v[k])<1e-9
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsP128','P128')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsP128'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')
if __name__=='__main__':guard();bvi();ctc();timing();credit();robust5.role();lemma.test();ctx_summary.summarize(False)

