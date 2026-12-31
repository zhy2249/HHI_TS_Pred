from nineteen import *
import diagnostic19,stats19,seal19,rd19
from statistics import median
def fixed():
 seal19.seal();diagnostic19.diagnostic(False)
 panel={r['cid']:r for r in tab19('panel')}
 assert len(panel)==44 and not {r['source']for r in panel.values()}&{v['source']for v in co.values()}
 raw=tab19('ctc');old={(v['cid'],v['label']):v for v in tab18('ctc')}
 a={(v['cid'],v['label']):v for v in raw}
 assert len(a)==len(raw)==308 and len(tab19('negative'))==31
 m={v['cid']:v for v in tab19('match')}
 z=json.loads((pub19/'matrix19.json').read_text())
 assert z['inputs']==sha(tb18/'ctc.csv') and z['panel']==sha(tb19/'panel.csv')
 for k,r in a.items():
  c,n=k;b=panel[c]
  assert b['source']==r['source'] and b['case']==r['case']and r['decoder']==z[n]
  assert r['frames']==r['checked']==b['frames']and r['events']==m[c]['events']
  assert int(r['bits'])==round(float(r['rate'])*int(r['frames'])*1000/int(r['fps']))
  if n=='Gate19':assert r['stream']==m[c]['Gate19'] and r['identity']=='0xD697' and int(r['header'])in [24,48]
  else:assert r==old[k]
 assert sum(int(v['checked'])for v in raw if v['label']=='Gate19')==1424
 assert sum(int(v['events'])for v in m.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd19.table(raw,True),strict=True):
  for u,v in zip(tab19(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   assert all(abs(float(u[k])-v[k])<1.e-9 for k in rd19.components)
 assert len(tab19('bd'))==165 and len(tab19('qp'))==660
 ref={(v['i'],v['label']):v for v in tab18('bvi_bits')}
 checks=tab19('bvi_bits')
 assert len(checks)==140
 for i,rows in by(checks,lambda v:v['i']).items():
  data={r['label']:r for r in rows}
  assert len(data)==4 and co[i]['part']=='check'and data['Current']['digest']==co[i]['source']
  for k in ['567','Current','Wave18']:assert data[k]['digest']==ref[i,k]['digest']
  for r in rows:
   for t,k in [('total','Current'),('vs567','567'),('vsWave18','Wave18')]:
    assert abs(float(r[t])-100*(int(data[k]['bits'])-int(r['bits']))/int(co[i]['bits']))<1e-9
 fields=['total','vs567','vsWave18','ideal','vsA4','vsSum512']
 for r,v in zip(report(checks,fields,['label']),tab19('bvi_charges'),strict=True):
  assert all(r[x]==v[x]for x in ['label','cfg'])and all(abs(float(v[k])-r[k])<1.e-9 for k in fields)
 print('verified 140 BVI rows, 165 curves and 660 QP substitutions')
def final():
 stats19.run(False)
 tm=tab19('times')
 assert len(tm)==216 and len(tab19('time_points'))==24
 pts={(r['cid'],r['label']):r for r in tab19('time_points')}
 ctc={(r['cid'],r['label']):r for r in tab19('ctc')}
 for k,v in pts.items():
  rows=[u for u in tm if (u['cid'],u['label'])==k and u['cycle']!='0']
  assert len(rows)==8 and sorted(int(r['order'])for r in rows)==[0,0,1,1,2,2,3,3]
  assert all(u['core']==('2'if u['cfg']=='LB'else'6')and ctc[k]['stream']==u['stream']and ctc[k]['decoder']==u['app']for u in rows)
  assert abs(float(v['seconds'])-median(float(u['cpu'])for u in rows))<1.e-9
  for t,b in [('timepct','Current'),('vs567','567'),('vsWave18','Wave18')]:
   assert abs(float(v[t])-100*float(v['seconds'])/float(pts[k[0],b]['seconds']))<1.e-8
 for v in tab19('time_summary'):
  for t in ('timepct','vs567','vsWave18'):
   assert abs(mean(float(u[t])for u in pts.values()if v['label']==u['label']and v['cfg']in ('all',u['cfg']))-float(v[t]))<1e-8
 print('native and predictor time ratios verified')
if __name__=='__main__':
 fixed()
 if 'fixed'not in sys.argv:final()
