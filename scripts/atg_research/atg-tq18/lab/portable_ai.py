from runner import *
from analysis import readtab
def check():
 import results as r
 r.led.self_test()
 for t in ['points','frames','curves','pairs','qp','mean','change','sensitivity','frame_type','leave']:
  path=root/'reference'/(t+'.csv')
  assert path.exists()
 pts=read(root/'reference/points.csv');fr=read(root/'reference/frames.csv')
 assert len(pts)==24 and len(fr)==96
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
 for a in read(root/'reference/mean.csv'):
  curves=[x for x in read(root/'reference/curves.csv')if x['cfg']==a['cfg'] and x['mode']==a['mode'] and x['ref']==a['ref']]
  assert len(curves)==2
  for k in r.led.BD:assert abs(stat.mean(float(v[k]) for v in curves)-float(a[k]))<1e-9
  print(a['cfg'],a['mode'],a['ref'],*(round(float(a[k]),5) for k in r.led.BD))
 print('Verified 24 AI native points and 96 frame records. No video invoked.')
if __name__=='__main__':check()
