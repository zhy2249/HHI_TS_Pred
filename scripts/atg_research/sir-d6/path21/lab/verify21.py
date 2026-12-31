from twentyone import *
import seal21,prices21,combined21,ranking21,projection21,packed21,bridge21,rd21,result21
from statistics import median
def fixed():
 seal21.seal()
 packed21.pack(write=False);bridge21.review('Line21',False)
 for k in ['law','shared','grid']:prices21.test(k,False)
 projection21.levels('lines',False);combined21.review(False);ranking21.rank(False)
 old={(r['i'],r['label']):r for r in tab18('bvi_bits')}
 x=tab21('bvi_bits');assert len(x)==245
 for i,vv in by(x,lambda r:r['i']).items():
  a={v['label']:v for v in vv};assert len(a)==7 and co[i]['part']=='check'
  for name in ('Current','567','Wave18'):assert a[name]['digest']==old[i,name]['digest']
  assert a['Current']['digest']==co[i]['source']and a['Current']['bits']==co[i]['bits']
  for v in vv:
   for k,b in [('total','Current'),('vs567','567'),('vsWave18','Wave18')]:
    assert abs(100*(int(a[b]['bits'])-int(v['bits']))/int(co[i]['bits'])-float(v[k]))<1.e-9
 fields=['total','vs567','vsWave18','vsA4','vsSum512','ideal']
 for r,v in zip(report(x,fields,['label']),tab21('bvi_charges'),strict=True):
  assert all(r[k]==v[k]for k in ('cfg','label'))and all(abs(float(v[k])-r[k])<1.e-8 for k in fields)
 print('BVI direct charges, development paths and frozen layouts verified')
 z=tab21('ctc');d={(u['cid'],u['label']):u for u in tab18('ctc')}
 a={(v['cid'],v['label']):v for v in z}
 assert len(a)==len(z)==440
 panel={v['cid']:v for v in tab21('panel')};m={u['cid']:u for u in tab21('match')}
 assert set(m)==set(panel)and len(panel)==44 and not ({v['source']for v in panel.values()}&{v['source']for v in co.values()})
 matrix=json.loads((pub21/'matrix21.json').read_text())
 assert matrix['inputs']==sha(tb18/'ctc.csv')and matrix['panel']==sha(tb21/'panel.csv')
 for (i,n),r in a.items():
  assert r['frames']==r['checked']==panel[i]['frames'] and r['events']==m[i]['events']
  assert r['case']==panel[i]['case'] and r['source']==panel[i]['source']
  assert r['decoder']==matrix[n] and int(r['bits'])==round(float(r['rate'])*int(r['frames'])*1000/int(r['fps']))
  if n in result21.new:assert r['stream']==m[i][n]and int(r['header'])in (24,48)
  else:assert r==d[i,n]
 assert sum(int(q['frames'])for q in z if q['label']in result21.new)==5696 and sum(int(v['events'])for v in m.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd21.table(z,True),strict=True):
  for u,v in zip(tab21(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   assert all(abs(float(u[k])-v[k])<1.e-9 for k in rd21.components)
 assert len(tab21('bd'))==429 and len(tab21('qp'))==1716
 neg=tab21('negative')
 assert all(int(v['exit'])and v['frames']=='0'for v in neg)
 for f in result21.new:assert {v['source']for v in neg if v['app']==f}.issuperset(set(result21.new)-{f})
 print('429 BD curves, 1716 QP substitutions verified')
def final():
 result21.exposure(False);result21.costs(False)
 tm=tab21('times')
 pts={(r['cid'],r['label']):r for r in tab21('time_points')}
 ctc={(r['cid'],r['label']):r for r in tab21('ctc')}
 assert len(tm)==336 and sum(int(r['checked'])for r in tm)==10920 and len(pts)==42
 for k,v in pts.items():
  rows=[u for u in tm if (u['cid'],u['label'])==k and u['cycle']!='0']
  assert len(rows)==7 and sorted(int(r['order'])for r in rows)==list(range(7))
  assert all(u['core']==('2'if u['cfg']=='LB'else'6')and ctc[k]['stream']==u['stream']and ctc[k]['decoder']==u['app']for u in rows)
  assert abs(float(v['seconds'])-median(float(u['cpu'])for u in rows))<1.e-9
  for t,b in [('timepct','Current'),('vs567','567'),('vsWave18','Wave18')]:
   assert abs(float(v[t])-100*float(v['seconds'])/float(pts[k[0],b]['seconds']))<1.e-8
 for v in tab21('time_summary'):
  for t in ('timepct','vs567','vsWave18'):
   assert abs(mean(float(u[t])for u in pts.values()if v['label']==u['label']and v['cfg']in ('all',u['cfg']))-float(v[t]))<1.e-8
 print('native time, resources and interaction verified')
if __name__=='__main__':
 fixed()
 if 'partial' not in sys.argv:final()
