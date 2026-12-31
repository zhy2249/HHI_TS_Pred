from twentynine import *
import build29,packet29,finish29,gains29,front29,review29,variance29,reviewb29,rd29,results29,time29,effect29,paper29
def same(k,rows):
 v=tab29(k);assert len(v)==len(rows),k
 for u,r in zip(v,rows):
  assert u.keys()==r.keys(),k
  for a in u:
   if str(r[a])!=u[a]:assert abs(float(u[a])-float(r[a]))<1.e-8*(1+abs(float(r[a]))),(k,a)
def verify():
 source=json.loads((pub29/'frozen.json').read_text());assert sha(pub29/'frozen.json')=='af8ed455ac1c1ecf98ac0465776a91b28cf40e3c2ee29b93f659937a78c1318d'
 check=json.loads((pub29/'matrix29.json').read_text());assert check['design']==sha(pub29/'frozen.json')and sha(pub28/'matrix28.json')==source['parent']
 for s,v in source['files'].items():
  if (root/s).exists()or Path(s).suffix not in ('','.o'):assert sha(root/s)==v,s
 cards=build29.pack(False);build29.replay(cards,False)
 assert cards==source['candidates']
 for a in cards:
  assert a['model']+a['base']+a['routing']==a['full']
  assert a['digest']==sha(work29/a['file'])
  assert a['buf']==a['active']+16
  assert check[a['name']]==source['files']['path29/work/'+a['name']+'/Read'+a['name']]
  for g in tab29('pre'):
   if g['label']==a['name']:
    z,=[q for q in tab29('merge')if q['i']==g['i']and q['name']==a['key']]
    assert z['digest']==g['digest']and z['payload']==g['payload']and g['app']==check[a['name']]
 assert len(tab29('pre'))==24 and sum(int(t['frames'])for t in tab29('pre'))==588
 assert sum(int(x['verified'])for x in tab29('merge'))==156156294
 assert len(tab29('derivatives'))==128 and max(float(x['scaled'])for x in tab29('derivatives'))<.00005
 e,=tab29('example');r=[{k:int(z)for k,z in x.items()}for x in tab29('lanes')]
 assert sum(x['x']*x['w']+x['h']*x['r']for x in r)+64*int(e['s'])==int(e['score'])==390
 assert (sum(x['x']*x['add'] for x in r)+32)>>6==int(e['change'])==-12
 assert int(e['new_score'])==378 and int(e['row'])==434 and int(e['old'])==437
 assert e['digest']==next(a['digest']for a in tab29('merge')if a['i']==e['stream']and a['name']=='V160')
 for x in r:
  assert (x['before']+2)>>2==x['add']
  assert (x['x']*x['gain']+1024)>>11==x['direction']
  assert x['w0']==(-x['direction']*(2*int(e['row'])+1)+512)>>10
  assert x['w1']==x['w0']+x['direction']and x['after']==x['before']+x['w'+e['truth']]
 packet29.evaluate(False);finish29.evaluate29(False);gains29.gains29(save=False);front29.analyze(False)
 for n in ['pace','merge','split']:review29.evaluate(n,False)
 variance29.calc(False);reviewb29.review(False)
 test=tab29('ctc');assert len(test)==1628
 rows={(r['cid'],r['label']):r for r in test}
 frozen=[v['name']for v in cards]
 assert all(z==rows[z['cid'],z['label']]for z in tab28('ctc'))
 assert len(tab29('negative'))==111 and all(q['code']!='0' and q['frames']=='0' for q in tab29('negative'))
 assert len(tab29('packets'))==308
 for q in tab29('packets'):
  row=rows[q['cid'],q['label']]
  assert row['order']==q['digest'] and row['payload']==q['payload']
  if q['label']in frozen:assert q['converted']=='0'
 for q in tab29('checks'):
  for name in frozen:
   r=rows[q['cid'],name];assert r['stream']==q[name]and r['checked']==r['frames']==q['frames']
   assert r['decoder']==check[name]and r['header']in ('24','48')
 assert len(tab29('checks'))==44 and sum(int(q['frames'])for q in test if q['label']in frozen)==4272
 per,roll,sel,qp=rd29.table(test,True)
 for tag,data in [('bd',per),('bd_summary',roll),('qp',sel),('qp_summary',qp)]:same(tag,data)
 for n in frozen:
  s=[q for q in per if q['label']==n and q['ref']=='Lite28']
  assert len(s)==11 and all(r['bd_611_pct']<0 for r in s)
 results29.results(False);time29.summary(False);effect29.report29(False)
 for q in tab29('times'):
  z=rows[q['cid'],q['label']]
  assert q['app']==z['decoder']and q['stream']==z['stream']and q['checked']==z['frames']
 assert len(tab29('times'))==336
 paper29.write(False)
 print('verified model identities, integer examples, split training, packets and source checks, 132 candidate streams, 111 rejections, four-point integrations and 336 timing records')
if __name__=='__main__':verify()
