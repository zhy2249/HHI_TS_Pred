from twentyeight import *
import numpy as np
import result28,reviewb28,time28,rate28,rd28,pack28,round28,eval28,bench28,tally28,direct28,evolve28
def equal(k,rows):
 v=tab28(k)
 assert len(v)==len(rows),k
 for u,r in zip(v,rows):
  assert u.keys()==r.keys(),k
  for a in u:
   if str(r[a])!=u[a]:assert abs(float(u[a])-float(r[a]))<1e-8*(1+abs(float(r[a]))),(k,a)
def early():
 key=pub28/'frozen.json'
 assert sha(key)=='d3dec770afd3185af5f5467295c1b55e61fbec6026f91662926260a52baefc31'
 for k,h in json.loads(key.read_text())['files'].items():assert h==sha(root/k),k
 cards=pack28.create(False)
 c,p=evolve28.run(False);equal('autoregression',c);assert p.tobytes()==(work28/'evolution.i16').read_bytes()
 c,p=direct28.generate(False);equal('projection',c);assert p.tobytes()==(work28/'heads.i16').read_bytes()
 eval28.summarize('pilot',False)
 round28.review('round',False);round28.review('share',False);bench28.report28(False)
 checks={z['label']:z for z in tab28('layout')}
 st={z['label']:z for z in tab28('stock')}
 for c in cards:
  n=c['name'];assert c['fixed']==14114+c['params']
  assert int(checks[n]['bank'])==c['params']==int(st[n]['bank'])
  assert c['row']==int(checks[n]['entry'])and int(st[n]['live'])==int(c['state'])and st[n]['old_ep']=='same'
  vals={z['i']:z for z in tab28('packed')if z['label']==n}
  for k,size in [('audit',25),('pre',8),('pre2',8)]:
   x=[z for z in tab28(k)if z['label']==n]
   assert len(x)==size and all(q['digest']==vals[q['i']]['digest']for q in x)
   if k=='pre2':assert all(q['app']==st[n]['app'] and q['check']==q['frames']for q in x)
   else:assert all(q['payload']==vals[q['i']]['payload']for q in x)
   if k=='audit':assert all(q['converted']=='0'for q in x)
 for q in tab28('proof'):
  n=q['model'];assert q['table']==st[n]['bank']and q['state']==st[n]['live']and int(q['cases'])==1362*64 and q['wrong']=='1'
 rows=[{k:int(t)for k,t in r.items()}for r in tab28('example')];assert len(rows)==16
 assert sum(((q['old']+4)>>3)*q['read']for q in rows)==rows[0]['memory']
 for q in rows:
  assert q['score']==q['local']+q['base']+q['memory']and q['tick']==(q['score']+128)>>8
  assert q['early']==((q['old']*q['decay']+128)>>8)+((q['sum']*q['drive']+4)>>3)
  assert q['after']==max(-12288,min(12288,q['early']+16*q['bias'+str(q['y'])]))
 reviewb28.review(False)
def audit():
 early()
 checks=tab28('checks');src=tab28('ctc')
 assert len(src)==1496 and len(checks)==44 and sum(int(x['frames'])for x in checks)==1424
 files={z['label']:z for z in tab28('catalog')}
 for x in checks:
  ix={w['label']:w for w in src if w['cid']==x['cid']}
  assert len(ix)==34 and ix['Current']['stream']==x['source']
  for tag in ['Fork28','Wide28','Line28','Lite28']:
   q=ix[tag];assert x[tag]==q['stream']and q['frames']==q['checked']and files[tag]['program']==q['decoder']
  pkt=[q for q in tab28('packets')if q['cid']==x['cid']];assert len(pkt)==7
  for v in pkt:
   r=ix[v['label']];assert r['order']==v['digest']and r['payload']==v['payload']
   if v['label']!='Joint24':assert v['converted']=='0'
 neg=tab28('negative');assert len(neg)==124 and all(a['frames']=='0'and a['code']!='0'for a in neg)
 for q in tab28('pre2'):assert files[q['label']]['program']==q['app']and co[q['i']]['part']=='select'
 result28.results(False);rate28.detail(False)
 for k,q in zip(('bd','bd_summary','qp','qp_summary'),rd28.table(src,True),strict=True):equal(k,q)
 m={z['label']:z['program']for z in tab28('sections')}
 for r in tab28('times'):
  q,=[z for z in src if z['label']==r['label']and z['cid']==r['cid']]
  assert q['stream']==r['stream'] and r['app']==m[r['label']] and r['checked']==q['frames']
 time28.summary(False)
 print('matched direct models, raw and compact streams, markov fit, checksums, curves and timing')
if __name__=='__main__':audit()
