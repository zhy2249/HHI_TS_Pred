from twentyfive import *
import result25,review25,time25,rate25,rd25,pack25,roles25,cut25,chart25,eval25,stem25,law25,code25,adaptive25
def equal(k,rows):
 v=tab25(k)
 assert len(v)==len(rows),k
 for u,r in zip(v,rows):
  assert u.keys()==r.keys(),k
  for a in u:
   if str(r[a])!=u[a]:assert abs(float(u[a])-float(r[a]))<1e-9*(1+abs(float(r[a]))),(k,a)
def audit():
 key=pub25/'frozen.json'
 assert sha(key)=='3691c0275f6338a8542e37dc54380027ac2ec6a57a8a1c95f34734ae4c755f3f'
 for k,h in json.loads(key.read_text())['files'].items():assert h==sha(root/k),k
 pack25.pack(False)
 checks=tab25('checks');src=tab25('ctc')
 assert len(src)==968 and len(checks)==44 and sum(int(x['frames'])for x in checks)==1424
 files={z['label']:z for z in tab25('catalog')}
 for x in checks:
  ix={w['label']:w for w in src if w['cid']==x['cid']}
  assert len(ix)==22 and ix['Current']['stream']==x['source']
  for tag in ['Keep25','Entry25','Side25','Path25']:
   q=ix[tag];assert x[tag]==q['stream']and q['frames']==q['checked']and files[tag]['program']==q['decoder']
  pkt=[q for q in tab25('packets')if q['cid']==x['cid']];assert len(pkt)==7
  for v in pkt:
   r=ix[v['label']];assert r['order']==v['digest']and r['payload']==v['payload']
 neg=tab25('negative');assert len(neg)==76 and all(a['frames']=='0'and a['code']!='0'for a in neg)
 for q in tab25('pre'):assert files[q['label']]['program']==q['app']and co[q['i']]['part']=='select'
 roles25.analyze(write=False);chart25.roll(False);cut25.totals(False)
 for k in ('loop','slim','tune'):eval25.summarize(k,False)
 for k,w in [('projection',stem25.analyze),('affine',law25.select),('law',code25.generate),('feedback',adaptive25.run)]:equal(k,w(False)[0])
 review25.review(False);result25.results(False);result25.bounds(False);rate25.detail(False)
 for k,q in zip(('bd','bd_summary','qp','qp_summary'),rd25.table(src,True),strict=True):equal(k,q)
 m={z['label']:z['program']for z in tab25('sections')}
 for r in tab25('times'):
  q,=[z for z in src if z['label']==r['label']and z['cid']==r['cid']]
  assert q['stream']==r['stream'] and r['app']==m[r['label']] and r['checked']==q['frames']
 time25.summary(False)
 print('matched models, comparisons, payments, rates, reconstruction evidence and time')
if __name__=='__main__':audit()
