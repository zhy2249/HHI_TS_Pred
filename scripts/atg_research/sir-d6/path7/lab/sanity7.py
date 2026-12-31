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
