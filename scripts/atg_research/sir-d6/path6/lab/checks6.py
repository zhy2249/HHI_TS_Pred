from six import *
import rd6
def guard():
 seal=dist/'frozen.json'
 assert sha(seal)=='bdff71358cbdb30ce6f96b161215d5bf87b7b1410193db111fb00093b11d73ca'
 matrix=json.loads((dist/'matrix6.json').read_text())
 assert sha(seal)==matrix['pair']
 for name,h in json.loads(seal.read_text())['files'].items():assert sha(root/name)==h,name
 assert len(co)==137 and len({r['seq']for r in co.values()})==29
 assert all(len({r['part']for r in arr})==1 for arr in by(co.values(),lambda v:v['seq']).values())
 assert not ({r['source']for r in co.values()}&{r['source']for r in take('panel')})
 for part,n,m in [('train',77,19),('select',25,4),('check',35,6)]:
  v=take('verify_'+part);a=take('events_'+part)
  assert len(v)==len({(q['label'],q['i'])for q in v})==2*n and len(a)==n
  d={q['i']:q for q in a}
  assert len({co[x['i']]['seq']for x in v})==m
  for x in v:
   i=x['i'];k=x['label']
   assert x['frames']==co[i]['frames'] and int(x['n'])==int(co[i]['regular'])+int(co[i]['ep'])
   assert co[i]['part']==part and k in ['Drift16','Fold16']
   if k=='Drift16':assert x['pre']==d[i]['digest']
   assert int(x['active'])-int(x['writes'])==int(x['continuations'])*(k=='Fold16')
   assert 0<int(x['peak'])<=32767
  if part!='check':
   h={x['i']:x for x in v if x['label']=='Drift16'}
   for u in take('queue_'+part):
    if u['delay']=='0':assert h[u['i']]['digest']==u['hash']
 assert sum(int(x['n'])for tag in ['train','select','check']for x in take('events_'+tag))==222127432
 for x in take('ab_points'):
  y={r['label']:r for r in take('verify_'+x['part'])if r['i']==x['i']}
  a,b=y['Drift16'],y['Fold16']
  assert abs(float(x['full'])-float(x['drift'])-float(x['fold'])-float(x['joint']))<1e-9
  assert abs(float(x['full'])-100*(float(a['before'])-float(b['cost']))/int(co[x['i']]['bits']))<1e-9
 for r,b in zip(report(take('ab_points'),'drift fold full joint write_cut implicit escape'.split(),['part']),take('ab_roll'),strict=True):
  for k,v in r.items():assert v==b[k] if isinstance(v,str)else abs(v-float(b[k]))<1e-9
 print('Freeze, provenance, scalar and compact records, 137 flows, 222127432 events, queued zero-delay and interaction checked')
def geometry():
 # The discrete map is monotone. Sign and interval extrema are tested in example6.cpp for every row and state.
 n=0
 for k in range(1424):
  for y in range(2):
   if y and any(j<=k<j+222 for j in (179,445,837)):continue
   assert 2*k+y-sum(min(222,max(0,k-j))for j in (179,445,837))==n;n+=1
 assert n==2182
 for r in take('bounds'):
  assert int(r['dot'])<2**31 and int(r['hidden'])*2<32768 and int(r['base'])+int(r['shift'])+int(r['hidden'])<32768
 n=0
 for r in take('memory'):
  if r['label'] in ('Drift16','Fold16'):
   path=root/('path5/work/H2_8.dat'if r['label']=='Drift16'else'path6/work/Fold16.bin')
   assert int(r['fixed'])==path.stat().st_size and r['fp']==sha(path)
   assert int(r['fixed'])+321+98==int(r['net']) and int(r['drift'])==2724
   n+=1
 assert n==2
 print('Storage, compact bijection, integer bounds OK')
