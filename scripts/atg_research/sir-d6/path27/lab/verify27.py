from twentyseven import *
import result27,reviewb27,time27,rate27,rd27,pack27,expand27,trial27,pair27,cross27,reach27,frame27,factor27
def equal(k,rows):
 v=tab27(k)
 assert len(v)==len(rows),k
 for u,r in zip(v,rows):
  assert u.keys()==r.keys(),k
  for a in u:
   if str(r[a])!=u[a]:assert abs(float(u[a])-float(r[a]))<1e-9*(1+abs(float(r[a]))),(k,a)
def early():
 key=pub27/'frozen.json'
 assert sha(key)=='bd8d9d1d033bbcee84f075600fd06d210f9346682a120ba788fdf1b2acb09efe'
 for k,h in json.loads(key.read_text())['files'].items():assert h==sha(root/k),k
 cards=pack27.create(False);expand27.check(False)
 reach27.reachable(False);equal('lag',frame27.lag(False));factor27.review(False);equal('coherence',cross27.analyze(False))
 for k in ('trial','correct','refine','tune','trust','reduced'):trial27.review(k,False)
 equal('compose',pair27.detail(False))
 for c in cards:
  name=c['name'];assert int(c['fixed'])==44692-12960+int(c['cells'])
  vals={z['i']:z for z in tab27('packed')if z['label']==name}
  for k,size in [('audit',25),('pre',8)]:
   x=[z for z in tab27(k)if z['label']==name]
   assert len(x)==size and all(q['digest']==vals[q['i']]['digest']and q['payload']==vals[q['i']]['payload']for q in x)
  s,=[q for q in tab27('layout')if q['label']==name]
  assert int(s['bank'])==int(c['bank'])==(work27/c['model']).stat().st_size and int(s['cells'])==int(c['cells'])
 for z in tab27('example'):
  a,b,q,l,y,t0,t1,t2,c=[int(z[k])for k in ('start','b1','a1','drive','adjust','tap0','tap1','tap2','contrast')]
  v=max(-16128,min(16128,8*b-y+2*l*t0+((c*t1+1)>>1)+64*t2))
  assert int(z['target'])==v and int(z['finish'])==v+((q*(a-v)+128)>>8)
 reviewb27.review(False)
def audit():
 early()
 checks=tab27('checks');src=tab27('ctc')
 assert len(src)==1320 and len(checks)==44 and sum(int(x['frames'])for x in checks)==1424
 files={z['label']:z for z in tab27('catalog')}
 for x in checks:
  ix={w['label']:w for w in src if w['cid']==x['cid']}
  assert len(ix)==30 and ix['Current']['stream']==x['source']
  for tag in ['Twin27','Cell27','Joint27','Pair27']:
   q=ix[tag];assert x[tag]==q['stream']and q['frames']==q['checked']and files[tag]['program']==q['decoder']
  pkt=[q for q in tab27('packets')if q['cid']==x['cid']];assert len(pkt)==7
  for v in pkt:
   r=ix[v['label']];assert r['order']==v['digest']and r['payload']==v['payload']
 neg=tab27('negative');assert len(neg)==108 and all(a['frames']=='0'and a['code']!='0'for a in neg)
 for q in tab27('pre'):assert files[q['label']]['program']==q['app']and co[q['i']]['part']=='select'
 result27.results(False);rate27.detail(False)
 for k,q in zip(('bd','bd_summary','qp','qp_summary'),rd27.table(src,True),strict=True):equal(k,q)
 m={z['label']:z['program']for z in tab27('sections')}
 for r in tab27('times'):
  q,=[z for z in src if z['label']==r['label']and z['cid']==r['cid']]
  assert q['stream']==r['stream'] and r['app']==m[r['label']] and r['checked']==q['frames']
 time27.summary(False)
 print('matched models, costs, reachability, trajectory metrics, reconstruction records, curves and time')
if __name__=='__main__':audit()
