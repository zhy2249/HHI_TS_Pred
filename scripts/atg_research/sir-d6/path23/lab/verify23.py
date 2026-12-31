from twentythree import *
import seal23,review23,results23,cross23,inspect23,price23,rate23,time23,rd23
def equal(file,rows):
 src=tab23(file)
 assert len(src)==len(rows),file
 for old,v in zip(src,rows):
  assert old.keys()==v.keys(),file
  for k in old:
   if str(v[k])!=old[k]:assert abs(float(v[k])-float(old[k]))<1e-9*(1+abs(float(v[k]))),(file,k)
def audit():
 assert seal23.seal()=='1f5746b1c93497b2736a385b6a65748db4d7d1b1fa28baa2513ab3900e33daf5'
 checks=tab23('checks');src=tab23('ctc')
 assert len(src)==616 and len(checks)==44 and sum(int(x['frames'])for x in checks)==1424
 files={z['label']:z for z in tab23('catalog')}
 for x in checks:
  bylabel={v['label']:v for v in src if v['cid']==x['cid']}
  assert x['source']==bylabel['Current']['stream']
  for tag in ['Pulse23','Trim23','Mini23','Small23']:
   r=bylabel[tag]
   assert r['stream']==x[tag]and r['frames']==r['checked'] and r['decoder']==files[tag]['program']
 forged=tab23('negative');assert len(forged)==44 and all(int(v['code'])!=0 and v['frames']=='0'for v in forged)
 pre=tab23('pre')
 assert len(pre)==32 and sum(int(q['frames'])for q in pre)==784
 for c in pre:
  assert c['app']==files[c['label']]['program'] and co[c['i']]['part']=='select'
 for t in ('basis_r4_0','dc_r4_0','slim_r4_0','sweep_r1_0','sweep_r8_0','sweep_r2_0','sweep_r4_0','sweep_r4_1','root_r1_0','root_r1_1','root_r4_0','root_r2_0','root_r1_2'):
  price23.score(t,False,False)
 inspect23.compare(False);cross23.reportcross(False);review23.review(False);results23.collect(False);rate23.detail(False)
 for name,rows in zip(('bd','bd_summary','qp','qp_summary'),rd23.table(src,True),strict=True):equal(name,rows)
 if (tb23/'times.csv').is_file():
  m=json.loads((pub23/'matrix23.json').read_text())
  for r in tab23('times'):
   z,=[v for v in src if v['label']==r['curve']and v['cid']==r['cid']]
   assert z['stream']==r['stream'] and r['app']==m[r['label']] and r['checked']==z['frames']
  time23.summary(False)
  print('All controls, scores, frozen curves, memory and timing tables verified')
 else:print('Coding verification done, timing still pending')
if __name__=='__main__':audit()
