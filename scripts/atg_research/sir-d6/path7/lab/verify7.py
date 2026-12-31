from seven import *
import audit7,costs7,rd7
wk=w7;dist=r7;srcdir=src7;take=tab7;export=save7;tb=db
def guard():
 assert sha(dist/'frozen.json')=='15f2120c2a1ae22d407482e7db7ae6a81389e5ee7027a1b88eb88f83f90b2c24'
 assert sha(dist/'frozen.json')==json.loads((dist/'matrix7.json').read_text())['pair']
 for f,h in json.loads((dist/'frozen.json').read_text())['files'].items():assert sha(root/f)==h,f
 assert len(co)==137 and len({z['seq']for z in co.values()})==29
 assert all(len({q['part']for q in a})==1 for a in by(co.values(),lambda v:v['seq']).values())
 x=take('integrity');assert len(x)==len({u['i']for u in x})==102 and sum(int(u['nodes'])for u in x)==4224554
 assert sum(int(u['events'])for u in x)==132538337
 for part,n,g in [('select',25,4),('train',77,19)]:
  a=[q for q in x if q['part']==part];assert len(a)==n and len(set(q['seq']for q in a))==g
  d={v['i']:v for v in read(root/f'path6/tables/verify_{part}.csv') if v['label']=='Fold16'}
  for q in a:
   u=d[q['i']];assert q['digest']==u['digest'] and q['cost']==u['cost'] and q['events']==u['n']
 assert not ({row['source']for row in co.values()}&{row['source']for row in take('panel')})
 assert audit7.recover()==(wk/'Edge4.int').read_bytes()
 assert audit7.fixture()==[769,12,[-896,-1184,112,1244],[-7,-9,1,10],(30,100,21,-37),-1459,8,-6]
 print('Frozen Edge4 637 B rederived, all input digests and example OK')
def test_select():
 s={(z['type'],z['i']):z for z in take('front7')}
 original={q['i']:q for q in take('record_select')}
 assert len(original)==25 and len(take('ptfusion'))==225
 for q in take('ptfusion'):
  k=q['i'];assert k in original
  assert abs(float(q['gain'])-100*float(q['saved'])/int(co[k]['bits']))<1e-10
  if q['model']=='identity':assert q['digest']==original[k]['digest'] and float(q['gain'])==0
  if q['model']in ('count','chain'):
   prev=s['4'if q['model']=='count'else '9',k]
   assert abs(float(prev['gain'])-float(q['saved']))<1e-5
 for tag,point,indices,fields in [('rollfusion','ptfusion',['model'],['gain','touch','transfer']),('roll7','points7',['source','model'],['gain','cover']),('joint_summaryq','joint_streamq',['type','k','view'],['gain','move'])]:
  for a,b in zip(take(tag),report(take(point),fields,indices),strict=True):
   assert all(a[k]==b[k]for k in indices+['cfg'])and all(abs(float(a[k])-b[k])<1e-8 for k in fields)
 print('BVI held-out development controls and queue diagnostics OK')

def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path6/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','C8','Fold16'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsFold16','Fold16')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsFold16','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path6/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix7.json').read_text())
 assert matrix['inputs']==sha(root/'path6/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] =='Edge4' else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd7.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd7.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==9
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsFold16','Fold16')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsFold16'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')


if __name__=='__main__':guard();test_select();bvi();ctc();costs7.perform();timing()
