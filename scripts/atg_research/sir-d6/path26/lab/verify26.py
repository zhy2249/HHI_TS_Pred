from twentysix import *
import result26,review26,reviewb26,time26,rate26,rd26,pack26,lift26
def equal(k,rows):
 v=tab26(k)
 assert len(v)==len(rows),k
 for u,r in zip(v,rows):
  assert u.keys()==r.keys(),k
  for a in u:
   if str(r[a])!=u[a]:assert abs(float(u[a])-float(r[a]))<1e-9*(1+abs(float(r[a]))),(k,a)
def replay(key):
 inv={q['model']:q for q in tab26('plan')}
 ans=[];ref={q['i']:q for q in tab25('sample_select')}
 for i,r in by(tab26(key),lambda q:q['i']).items():
  a=co[i];b=r[0];assert a['part']=='select'and b['digest']==ref[i]['digest']
  for z in r[1:]:
   delta=lambda k:100*(float(z[k])-float(b[k]))/int(a['bits'])
   h=dict(i=i,cfg=a['cfg'],seq=a['seq'],qp=a['qp'])
   if key=='sweep':h.update(inv[z['model']],style=z['style']);fields=['model','width','kind','groups','style']
   else:h.update(bits=z['bits'],mode=z['mode']);fields=['bits','mode']
   h.update(payload=delta('payload'),cost=delta('cost'),first=delta('first'),rest=delta('cost')-delta('first'),**{f'g{k}':delta(f'g{k}')for k in range(7)})
   ans.append(h)
 equal(key+'_by',ans)
 equal(key+'_summary',report(ans,'payload cost first rest g0 g1 g2 g3 g4 g5 g6'.split(),fields))
def audit():
 key=pub26/'frozen.json'
 assert sha(key)=='7b289fb8a35ed9e7b38117ce3bdf29a9932f5bc8a4527b45d9c5287af016ab95'
 for k,h in json.loads(key.read_text())['files'].items():assert h==sha(root/k),k
 cards=pack26.pack(False);lift26.check(False)
 for k in ('readout','pal'):review26.run(k,False)
 for k in ('sweep','fixed'):replay(k)
 for c in cards:
  n=c['name']
  assert int(c['fixed'])==46468-6400+int(c['input'])
  vals={z['i']:z for z in tab26('packed')if z['label']==n}
  for k,size in [('audit',25),('pre',8)]:
   x=[z for z in tab26(k)if z['label']==n]
   assert len(x)==size and all(q['digest']==vals[q['i']]['digest']and q['payload']==vals[q['i']]['payload']for q in x)
  s,=[q for q in tab26('layout')if q['label']==n];assert int(s['bank'])==c['bank']==(work26/c['model']).stat().st_size and int(s['input'])==c['input']
 checks=tab26('checks');src=tab26('ctc')
 assert len(src)==1144 and len(checks)==44 and sum(int(x['frames'])for x in checks)==1424
 files={z['label']:z for z in tab26('catalog')}
 for x in checks:
  ix={w['label']:w for w in src if w['cid']==x['cid']}
  assert len(ix)==26 and ix['Current']['stream']==x['source']
  for tag in ['Byte26','Wide26','Mid26','Slim26']:
   q=ix[tag];assert x[tag]==q['stream']and q['frames']==q['checked']and files[tag]['program']==q['decoder']
  pkt=[q for q in tab26('packets')if q['cid']==x['cid']];assert len(pkt)==7
  for v in pkt:
   r=ix[v['label']];assert r['order']==v['digest']and r['payload']==v['payload']
 neg=tab26('negative');assert len(neg)==92 and all(a['frames']=='0'and a['code']!='0'for a in neg)
 for q in tab26('pre'):assert files[q['label']]['program']==q['app']and co[q['i']]['part']=='select'
 reviewb26.review(False);result26.results(False);rate26.detail(False)
 for k,q in zip(('bd','bd_summary','qp','qp_summary'),rd26.table(src,True),strict=True):equal(k,q)
 m={z['label']:z['program']for z in tab26('sections')}
 for r in tab26('times'):
  q,=[z for z in src if z['label']==r['label']and z['cid']==r['cid']]
  assert q['stream']==r['stream'] and r['app']==m[r['label']] and r['checked']==q['frames']
 time26.summary(False)
 print('matched models, comparisons, ranges, reconstruction records, rates and time')
if __name__=='__main__':audit()
