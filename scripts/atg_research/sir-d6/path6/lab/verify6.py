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

def credit():
 figs=take('confirm');assert len(figs)==220
 c={(x['cid'],x['label']):x for x in take('ctc')}
 keys=['Current','567','C8','Drift16','Fold16']
 d=by(take('cost'),lambda z:z['cid']);assert len(d)==44
 for v in figs:
  tag=keys[int(v['model'])];u=c[v['cid'],tag];pt=d[v['cid']]
  assert len(pt)==76 and v['payload']==u['payload']and v['order']==u['order']
  assert abs(sum(float(q[tag])for q in pt)-float(v['wide']))<.00000005
  assert v['ordered']==u['nominal']
 for v in take('cost_points'):
  i=v['cid'];x=c[i,'C8'];y=c[i,'Drift16'];den=int(c[i,'Current']['bits'])
  for k,f in [('gain','nominal'),('actual','bits'),('payload','payload')]:
   assert abs(100*(float(x[f])-float(y[f]))/den-float(v[k]))<1.e-7
  assert abs(float(v['gain'])-float(v['initial'])-float(v['later']))<1.e-8
 print('Event charges, probability row digests, integer payloads and actual differences OK')

def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path5/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 out={(z['i'],z['label']):z['digest'] for z in take('verify_check')}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','C8'])
  assert d['Drift16']['rowhash']==out[i,'Drift16'] and d['Fold16']['rowhash']==out[i,'Fold16']
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsC8','C8')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsC8','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path5/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix6.json').read_text())
 assert matrix['inputs']==sha(root/'path5/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Drift16','Fold16') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd6.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd6.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==8
 print('CTC records checked, 198 direct BD curves and 792 single QP substitutions recomputed')
def timing():
 s=take('times');u=take('time_points');c=take('ctc')
 assert len(u)==30 and len(s)==180 and sum(int(v['checked'])for v in s)==5850
 for z in u:
  part=[v for v in s if v['cid']==z['cid']and v['label']==z['label']and v['cycle']!='0']
  ref,=[r for r in c if r['cid']==z['cid'] and r['label']==z['label']]
  assert all(v['stream']==ref['stream']and v['app']==ref['decoder']and v['core']==('2'if z['cfg']=='LB'else '6')for v in part)
  assert sorted(int(v['order'])for v in part)==list(range(5))
  assert abs(median(float(v['cpu'])for v in part)-float(z['seconds']))<1e-9
  for key,base in [('timepct','Current'),('vs567','567'),('vsC8','C8')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsC8'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')

if __name__=='__main__':guard();geometry();bvi();ctc();timing();credit()
