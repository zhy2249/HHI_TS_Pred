from twentyfour import *
import evidence24,seal24,result24,review24,time24,rate24,timer24,score24,assess24,reportpost24,linear24,rd24,pack24
def equal(k,rows):
 v=tab24(k)
 assert len(v)==len(rows),k
 for u,r in zip(v,rows):
  assert u.keys()==r.keys(),k
  for a in u:
   if str(r[a])!=u[a]:assert abs(float(u[a])-float(r[a]))<1e-9*(1+abs(float(r[a]))),(k,a)
def audit():
 assert seal24.lock()=='423c95ca0128020569c6457ffa2c1d5f717e942633db8a361afecb90e9b4ada4'
 pack24.pack(False)
 checks=tab24('checks');src=tab24('ctc');d=tab24('division')
 assert len(d)==193 and sum(int(x['tests'])for x in d)==98816 and sum(int(x['fix'])for x in d)==4707 and sum(int(x['rem0'])for x in d)==0
 assert len(src)==792 and len(checks)==44 and sum(int(x['frames'])for x in checks)==1424
 files={z['label']:z for z in tab24('catalog')}
 for x in checks:
  ix={w['label']:w for w in src if w['cid']==x['cid']}
  assert len(ix)==18 and ix['Current']['stream']==x['source']
  for tag in ['Axis24','Band24','Fold24','Joint24']:
   q=ix[tag];assert x[tag]==q['stream']and q['frames']==q['checked']and files[tag]['program']==q['decoder']
 neg=tab24('negative');assert len(neg)==60 and all(a['frames']=='0'and a['code']!='0'for a in neg)
 for q in tab24('pre'):
  assert files[q['label']]['program']==q['app']and co[q['i']]['part']=='select'
 for q in tab24('arithmetic'):
  assert q['disagree']=='0'and int(q['points'])==48*385*512
 score24.summarize(False);timer24.summarize(False);assess24.score('flat',False);assess24.score('addr',False);reportpost24.collect(False)
 linear24.analyze(False);review24.review(False);result24.results(False);rate24.detail(False)
 for k,q in zip(('bd','bd_summary','qp','qp_summary'),rd24.table(src,True),strict=True):equal(k,q)
 if (tb24/'times.csv').exists():
  evidence24.check(False);m=json.loads((pub24/'readers.json').read_text())['apps']
  for r in tab24('times'):
   q,=[z for z in src if z['label']==r['label']and z['cid']==r['cid']]
   assert q['stream']==r['stream'] and r['app']==m[r['label']] and r['checked']==q['frames']
  time24.summary(False)
  print('matched all data, curves and measurements')
 else:print('matched coding results, time not yet verified')
if __name__=='__main__':audit()
