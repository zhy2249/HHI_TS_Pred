from twelve import *
import seal12,aggregate12,rd12,measure12,audit12
import numpy as np,math
take=tab12;tb=tb12;dist=pub12
def guards():
 assert sha(pub12/'frozen.json')=='977e9d4a51c8b01f66ff1cb202af722d6dde2d2c9835e9dd7908f5e0feeac842'
 seal12.freeze();seal12.check('check')
 for part in ['train','select']:
  data=[{k:x[k]for k in ('i','n','frames','digest','inner','cost')}for x in tab11('verified_'+part)if x['label']=='Pulse8']
  assert data==take('input_'+part)
  seen={x['i']:x for x in take('direct_'+part)}
  assert all(seen[v['i']]['n']==v['raw']for v in take('verified_'+part))
 assert not ({u['source'] for u in take('panel')}&{u['source'] for u in co.values()})
 tab={(x['i'],x['label']):x for x in take('bvi_bits')}
 for x in take('verified_check'):
  r=tab[x['i'],x['label']];assert r['rowhash']==x['digest']and abs(float(x['cost'])-float(r['nominal']))<.001
 for part in ('ctc','check'):
  a=take('sites_'+part);assert len(a)==(88 if part=='ctc'else 70)
  for x in a:
   assert int(x['raw'])==int(x['carried'])+int(x['planes'])
   assert abs(float(x['cost'])+float(x['inside'])+float(x['outside'])-float(x['base']))<.001
 points=take('lag_score')
 for r in points:
  q=co[r['i']];assert q['part']=='select'
  r.update(cfg=q['cfg'],seq=q['seq'],activation=100*int(r['active'])/max(1,int(r['n'])))
 fields='gain activation a b0 c d0'.split()
 for a,b in zip(report(points,fields,'k d b size'.split()),take('lag_comp'),strict=True):
  assert (a['k'],a['cfg'])==(b['k'],b['cfg']) and all(abs(a[k]-float(b[k]))<1e-9 for k in fields)
 aggregate12.summaries(False)
 print('BVI sign ordering, nominal decomposition, integer candidates and pre-freeze data OK')
def mathchecks():
 for n in (256,512):
  for dy in range(-2,130):
   tags=[((x-16*dy)%n,dy)for x in range(-2,130)]
   assert len(set(tags))==len(tags)
 # The tag keeps all y bits. The generation is cleared before reuse.
 for t in range(1,64):
  for y in range(128):
   for s in (-2,-1,1,2):
    v=t*1024+8*y+3+s
    assert (v&65528)==t*1024+y*8 and (v&7)-3==s and 0<v<65536
 q=np.fromfile(work12/'lag12.dat',dtype='<i2').reshape(6,4,6,2)
 assert abs(q[:2]).max()<=297
 # A posterior response to two positive, unit-amplitude signs in a row.
 inv=[60787,54471,49345,45100,41528,38480,35849,33554]
 def approx(x,d):
  k=d.bit_length()-1;return (x*inv[(d>>(k-3))-8]+(1<<(k+5)))>>(k+6)
 z=int(q[1,0,0,0])*approx(1,9)+int(q[1,0,0,1])*approx(1,33)
 print('address checks OK, example',q[1,0,0].tolist(),approx(1,9),approx(1,33),z,-((z+8192)>>14))


def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path11/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Pulse8'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsPulse8','Pulse8')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsPulse8','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path11/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix12.json').read_text())
 assert matrix['inputs']==sha(root/'path11/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Axis4','Axis8') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd12.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd12.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==17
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsPulse8','Pulse8')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsPulse8'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')

if __name__=='__main__':
 guards();mathchecks();bvi();ctc();measure12.run(False)
 if 'no-time' not in sys.argv:timing();audit12.calc(False)

def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path11/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Pulse8'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsPulse8','Pulse8')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsPulse8','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path11/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix12.json').read_text())
 assert matrix['inputs']==sha(root/'path11/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Axis4','Axis8') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd12.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd12.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==17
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsPulse8','Pulse8')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsPulse8'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')

if __name__=='__main__':
 guards();mathchecks();bvi();ctc();measure12.run(False)
 if 'no-time' not in sys.argv:timing();audit12.calc(False)
