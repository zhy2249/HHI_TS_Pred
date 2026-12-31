from common import *
def verify_anchors():
 locked=json.loads((dist/'frozen.json').read_text())
 for n,fp in locked['basis'].items():
  f=root/n
  if f.exists():assert sha(f)==fp,(n,fp)
  else:assert f.name=='qscore',n
 code=take('panel')
 assert len({x['case']for x in code})==len(code)==44
 assert len({x['source']for x in code}&{x['source']for x in co.values()})==0
 cohorts=take('sign_source_train')+take('sign_source_select')
 assert sum(int(x['frames'])for x in cohorts)==2278
 assert all(co[x['i']]['source']==x['src']for x in cohorts)
 for r in take('shadow'):
  assert co[r['i']]['part']=='select' and co[r['i']]['source']==r['src']
 guard={(x['i'],x['code'],x['prec']):x['digest']for x in take('q_select')+take('locked_check')}
 a=take('equivalence')
 assert len(a)==2*60 and len({(r['i'],r['code'])for r in a})==120
 for v in a:assert guard[v['i'],v['code'],v['prec']]==v['digest']
 for v in take('live'):assert v['digest']==guard[v['i'],'Flux','8']
 assert sum(int(x['n']) for x in a)==2*121354896
 print('Frozen candidates, weights, calibration and 60 ordered units verified')
def verify_points():
 anchors={r['cid']:r for r in take('panel')};keys={r['cid']:r for r in take('match')}
 points=take('ctc');a={(r['cid'],r['label']):r for r in points}
 assert len(a)==len(points)==220
 for r in points:
  x=anchors[r['cid']];y=keys[r['cid']]
  assert r['events']==y['events'] and r['checked']==y['frames']==x['frames']
  assert x['case']==r['case'] and x['source']==r['source']==a[r['cid'],'Current']['stream']
  assert x['ref567']==a[r['cid'],'567']['stream']
  assert r['identity']==dict(Current='none',A4='0xD5A4',Mix4='0xD634',Flux8='0xD638',**{'567':'0xB13E'})[r['label']]
 assert sum(int(r['checked'])for r in points)==7120
 assert sum(int(r['events'])for r in keys.values())==66076500
 print('44 replay inputs, 220 stream records and 7120 frame hashes')
def verify_times():
 t0=take('times');runs=take('time_points')
 assert len(runs)==30 and len(t0)==180
 for x in runs:
  samples=[r for r in t0 if x['cid']==r['cid']and x['label']==r['label']and r['cycle']!='0']
  assert len(samples)==5 and len({r['order'] for r in samples})==5
  assert abs(median(float(y['cpu'])for y in samples)-float(x['seconds']))<1.e-8
  assert all(y['checked']==x['frames']for y in samples)
 for r in take('time_summary'):
  avg=mean(float(x['timepct'])for x in runs if x['label']==r['label']and r['cfg']in ('all',x['cfg']))
  assert abs(avg-float(r['timepct']))<1e-8
 print('180 timing records including warmups')
def curves():
 import rd
 r=rd.table(take('ctc'),True)
 for tab,rows in zip(['bd','bd_summary','qp','qp_summary'],r):
  ref=take(tab);assert len(ref)==len(rows)
  for q,w in zip(ref,rows):
   assert q['label']==w['label'] and q['ref']==w['ref']
   assert all(abs(float(q[k])-float(w[k]))<1.e-9 for k in rd.components)
 print('BD-rate and QP substitutions checked')
if __name__=='__main__':
 verify_anchors();verify_points();verify_times();curves()
