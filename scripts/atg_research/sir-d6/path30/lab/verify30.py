from thirty import *
import pack30,integrity30,cancellation30,early30,review30,reviewb30,results30,rd30,time30,effect30,rate30,paper30
def same(k,rows):
 v=tab30(k);assert len(v)==len(rows),k
 for u,r in zip(v,rows):
  assert u.keys()==r.keys(),k
  for a in u:
   if str(r[a])!=u[a]:assert abs(float(u[a])-float(r[a]))<1.e-8*(1+abs(float(r[a]))),(k,a)
def example():
 head,=tab30('example');a={k:int(v) for k,v in head.items()};rows=tab30('lanes');total=0;assert len(rows)==8
 for index,u in enumerate(rows):
  r={k:int(v)for k,v in u.items()}
  assert r['F']==64*sum(r['F'+str(k)]for k in range(4))
  assert r['M']==(r['a']*(r['H']+r['F'])+128)>>8 and r['Z']==(r['H']+r['F']+4)>>3
  assert r['W']==r['r']+((r['rawTerm']*((a['raw']>>1)-128)+64)>>7)+((r['sumTerm']*a['S']+32)>>6)
  assert r['obs']==64*r['v']+((r['D']+2)>>2) and r['term']==64*r['W']*r['Z']+r['obs']*r['x']
  assert r['gate']==(r['gamma']*r['F']+32)>>6 and r['drive']==(r['k']*a['S']+4)>>3
  assert r['after']==min(12288,max(-12288,r['M']-r['F']+r['gate']+r['drive']+16*r['b'+str(a['y'])]))
  loc=9042+a['task']*16+index*2
  gain=int.from_bytes((work30/'Slim30.bin').read_bytes()[loc:loc+2],'little',signed=True)
  step=(gain*r['x']+1024)>>11
  assert r['Dafter']==max(-32768,min(32767,r['D']+((step*a['error']+512)>>10)))
  total+=r['term']
 assert a['sum']==total==28869 and a['stage']==64*a['S']+((total+32)>>6)==963
 assert a['q']==130 and a['error']==1024*a['y']-2*a['q']-1
def verify():
 source=json.loads((pub30/'frozen.json').read_text());assert sha(pub30/'frozen.json')=='01bbdd9b064f7839153efb46dc6fb2c9044677699f004548158db09477a61e44'
 check=json.loads((pub30/'matrix30.json').read_text());assert check['design']==sha(pub30/'frozen.json')and sha(pub29/'matrix29.json')==source['parent']
 for s,v in source['files'].items():
  if (root/s).exists()or Path(s).suffix not in ('','.o'):assert sha(root/s)==v,s
 cards=pack30.pack(False);pack30.replay(cards,False)
 assert cards==source['candidates']
 for a in cards:
  assert a['params']+a['base']+a['route']==a['fixed']==23768+a['vector']+a['gate']+a['slope']
  assert a['digest']==sha(work30/a['file'])and a['state']==608
  assert check[a['name']]==source['files']['path30/work/'+a['name']+'/Read'+a['name']]
  for g in tab30('pre'):
   if g['label']==a['name']:
    z,=[q for q in tab30('integer')if q['i']==g['i']and q['label']==a['name']]
    assert z['digest']==g['digest']and z['payload']==g['payload']and g['app']==check[a['name']]
 assert len(tab30('pre'))==24 and sum(int(t['frames'])for t in tab30('pre'))==588
 integrity30.test();example()
 cancellation30.solve(False);early30.evaluate('early',False)
 for k in ('flex','high','qat'):review30.match(k,False)
 reviewb30.review(False);rate30.detail(False)
 test=tab30('ctc');assert len(test)==1760
 rows={(r['cid'],r['label']):r for r in test}
 frozen=[v['name']for v in cards]
 assert all(z==rows[z['cid'],z['label']]for z in tab29('ctc'))
 assert len(tab30('negative'))==120 and all(q['code']!='0'and q['frames']=='0'for q in tab30('negative'))
 assert len(tab30('packets'))==308
 for q in tab30('packets'):
  row=rows[q['cid'],q['label']]
  assert row['order']==q['digest']and row['payload']==q['payload']
  if q['label']in frozen:assert q['converted']=='0'
 for q in tab30('checks'):
  for name in frozen:
   r=rows[q['cid'],name];assert r['stream']==q[name]and r['checked']==r['frames']==q['frames']
   assert r['decoder']==check[name]and r['header']in ('24','48')
 assert len(tab30('checks'))==44 and sum(int(q['frames'])for q in test if q['label']in frozen)==4272
 per,roll,sel,qp=rd30.table(test,True)
 for tag,data in [('bd',per),('bd_summary',roll),('qp',sel),('qp_summary',qp)]:same(tag,data)
 for n in frozen:
  s=[q for q in per if q['label']==n and q['ref']=='Lean29']
  assert len(s)==11 and all(r['bd_611_pct']<0 for r in s)
 results30.results(False);time30.summary(False);effect30.report30(False)
 for q in tab30('times'):
  z=rows[q['cid'],q['label']]
  assert q['app']==z['decoder']and q['stream']==z['stream']and q['checked']==z['frames']
 assert len(tab30('times'))==336
 paper30.write(False)
 print('verified observables, scalar and vector summaries, example, controls, streams, curves and timing')
if __name__=='__main__':verify()
