from common import *
import check_small
def verify():
 check_small.verify_anchors()
 check_small.verify_points()
 check_small.verify_times()
 check_small.curves()
 matches={r['cid']:r for r in take('panel')}
 timers=take('times')
 assert len({t['cid']for t in timers})==6
 assert len([x for x in matches.values() if x['time']=='1'])==6
 coverage=take('arithmetic');assert len(coverage)==350
 stored={(v['i'],v['code']+'_'+v['prec']):v['digest']for v in take('locked_check')}
 for i,z in by(coverage,lambda a:a['i']).items():
  assert co[i]['part']=='check'and len(z)==10 and len(set(q['label']for q in z))==10
  base=next(t for t in z if t['label']=='Current');parent=next(t for t in z if t['label']=='567')
  assert base['digest']==co[i]['source'] and base['bits']==co[i]['bits']
  for a in z:
   budget=int(base['bits'])
   assert abs(100*(budget-int(a['bits']))/budget-float(a['total']))<1e-10
   if a['label']!='Current':assert abs(100*(int(parent['bits'])-int(a['bits']))/budget-float(a['actual']))<1e-10
 for cfg in ['LB','RA']:
  z=[x for x in take('ctc_units') if x['cfg']==cfg]
  assert len(z)==10
  assert abs(sum(float(x['delta'])-float(x['first'])-float(x['rest'])for x in z))<1.e-7
 s=take('ctc')
 for q in s:
  m=matches[q['cid']]
  assert q['source']==m['source'] and q['ref_bits']==m['ref_bits']
  assert all(q[x]==m[x]for x in ['y','u','v','fps','seq','start','qp','frames','cfg','case'])
  assert int(q['bits'])==round(float(q['rate'])*int(q['frames'])*1000/int(q['fps']))
  assert int(q['header'])in ([0]if q['label']=='Current'else [24,48])
 print('PASS all BVI charges, selected identity map, CTC 44x5 and timed 6x5x6')
if __name__=='__main__':verify()
