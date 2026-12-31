from runner import *
from analysis import readtab
def check():
 import results as r
 r.led.self_test()
 for t in ['points','frames','curves','pairs','qp','mean','timing','times','rounds','change','sensitivity','frame_type','leave']:
  path=root/'reference'/(t+'.csv')
  assert path.exists()
 pts=read(root/'reference/points.csv');fr=read(root/'reference/frames.csv')
 assert len(pts)==72 and len(fr)==1656
 for p in pts:
  z=[f for f in fr if f['seq']==p['seq'] and f['mode']==p['mode'] and f['cfg']==p['cfg'] and f['qp0']==p['qp']]
  assert len(z)==int(p['md5'])==int(p['n'])
  assert sum(int(f['bits']) for f in z)==int(p['bits'])
  for k in 'yuv':assert abs(stat.mean(float(f[k]) for f in z)-float(p[k]))<1e-9
  fps=30 if p['seq']==titles[0]else 60
  assert abs(int(p['bits'])*fps/int(p['ts'])/int(p['n'])/1000 - float(p['kbps']))<1e-9
 data={(p['mode'],p['cfg'],p['seq'],int(p['qp'])):p for p in pts}
 for z in read(root/'reference/curves.csv'):
  c,t,m,b=[z[k] for k in ('cfg','seq','mode','ref')]
  rows=[]
  for q in Q:
   x=dict(status='measured',anchor_record_status='pass',test_record_status='pass',qp=q)
   for k,w in [('anchor',b),('test',m)]:
    a=data[w,c,t,q];x.update({k+'_'+s:float(v) for s,v in r.measure(a).items()})
   rows.append(x)
  d=r.led.sequence_result(rows)
  assert d['status']=='complete'
  for k in r.led.BD:assert abs(d[k]-float(z[k]))<1e-8
 times=read(root/'reference/rounds.csv')
 assert len(times)==7*72
 for c in r.cfgs:
  for m in r.modes[1:]:
   avg=next(x for x in read(root/'reference/mean.csv')if x['cfg']==c and x['mode']==m and x['ref']=='Current')
   curves=[x for x in read(root/'reference/curves.csv')if x['cfg']==c and x['mode']==m and x['ref']=='Current']
   for k in r.led.BD:assert abs(stat.mean(float(v[k]) for v in curves)-float(avg[k]))<1e-9
   enc=[];dec=[]
   for t in titles:
    for q in Q:
     enc.append(100*float(data[m,c,t,q]['cpu'])/float(data['Current',c,t,q]['cpu']))
     val=lambda l:stat.median(float(v['cpu'])for v in times if v['cfg']==c and v['seq']==t and int(v['qp'])==q and v['mode']==l and int(v['it'])>0)
     dec.append(100*val(m)/val('Current'))
   mt=next(x for x in read(root/'reference/timing.csv')if x['cfg']==c and x['seq']=='avg' and x['mode']==m and x['ref']=='Current')
   assert abs(stat.mean(enc)-float(mt['enc_pct']))<1e-9 and abs(stat.mean(dec)-float(mt['dec_pct']))<1e-9
   print(c,m,*(round(float(avg[k]),5)for k in r.led.BD),round(stat.mean(enc),3),round(stat.mean(dec),3))
 print('Verified 72 native point records and 1656 frame records. No video invoked.')
if __name__=='__main__':check()
