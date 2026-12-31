from nine import *
import kernel9,seal9,impact9,rd9,audit9,measure9
take=tab9;dist=pub9;tb=tb9
def guards():
 lock=dist/'frozen.json'
 assert sha(lock)=='28c5bbf9fb3c988da3c925b2afbca4ca8740276ebba872a9e8d4cad9c7ef48f5'
 assert sha(lock)==json.loads((dist/'matrix9.json').read_text())['pair']
 for f,h in json.loads(lock.read_text())['files'].items():assert sha(root/f)==h,f
 assert len(co)==137 and len(set(x['seq'] for x in co.values()))==29
 assert all(len({v['part']for v in rows})==1 for rows in by(list(co.values()),lambda u:u['seq']).values())
 for tag in ('train','select','check'):seal9.check(tag)
 assert not ({u['source']for u in co.values()}&{u['source']for u in take('panel')})
 assert take('Ttrain16')==take('Dtrain16')==read(root/'path6/tables/Jtrain16.csv')
 assert sum(int(q['scored'])for q in take('Ttrain16'))==106760357
 for tag in ['train','select']:
  orig={q['i']:q for q in read(root/('path8/tables/match_'+tag+'.csv'))if q['label']=='Proj4'}
  y=take('observed_'+tag);assert len(y)==len(orig)
  for r in y:
   assert r['digest']==orig[r['i']]['digest']and r['cost']==orig[r['i']]['cost']
  hist=[v for v in take('depth')if v['part']==tag]
  assert len(hist)==16 and abs(sum(float(z['fraction'])for z in hist)-1)<1.e-8
 for s in ('books','matched','packed','project','joint9','final'):
  arr=take(s+'_test');ref={q['i']:q for q in take('observed_select')}
  for q in arr:
   i=q['i'];v=co[i];assert v['part']=='select'
   if q['model']=='base' or q['model']=='T16_0_6_128':assert ref[i]['digest']==q['hash']
   assert abs(float(q['cost'])+float(q['bits'])-float(ref[i]['cost']))<1e-3
   q.update(seq=v['seq'],cfg=v['cfg'])
   for k in ['bits','control','coeff','ep']:q[k]=float(q[k])*100/int(v['bits'])
  cols=['bits','control','coeff','ep']
  for a,b in zip(take(s+'_score'),report(arr,cols,['model']),strict=True):
   assert (a['model'],a['cfg'])==(b['model'],b['cfg'])and all(abs(float(a[k])-b[k])<1e-8 for k in cols)
 normal={q['i']:q['hash']for q in take('joint9_test')if q['model']=='D6_shift_2'}
 packed={q['i']:q['hash']for q in take('packed_test')if q['model']=='F80P4'}
 assert normal==packed and len(normal)==25
 for x in take('bounds'):
  assert int(x['direction'])<32768 and int(x['input'])+16128<32768 and int(x['dot'])<2**31
 y={(q['i'],q['label']):q for q in take('bvi_bits')}
 for q in take('verified_check'):
  r=y[q['i'],q['label']];assert q['digest']==r['rowhash']and abs(float(q['cost'])-float(r['nominal']))<1e-4
 print('Fitting cohorts, matching gradients sample counts, compression controls, deployable row checks OK')
def mathchecks():
 from fractions import Fraction as Q
 # D + u v^T, verify the backward quadratic form in a two-coordinate example.
 a=[Q(1,2),Q(1,4)];u=[Q(1,4),-Q(1,8)];v=[1,-1];R=[[3,1],[1,2]]
 def matvec(A,z):return [sum(a*b for a,b in zip(r,z))for r in A]
 def dot(p,q):return sum(a*b for a,b in zip(p,q))
 J=[[a[i]*(i==j)+u[i]*v[j] for j in range(2)] for i in range(2)]
 z=matvec(R,u)
 B=[[a[i]*a[j]*R[i][j]+a[i]*z[i]*v[j]+a[j]*z[j]*v[i]+dot(u,z)*v[i]*v[j]for j in range(2)]for i in range(2)]
 for i in range(-16,17):
  for j in range(-16,17):
   x=[i,j];w=matvec(J,x);assert dot(w,matvec(R,w))==dot(x,matvec(B,x))
 print('Rank-one pullback checked over 1089 exact examples')

def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path8/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Proj4'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsProj4','Proj4')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsProj4','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path8/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix9.json').read_text())
 assert matrix['inputs']==sha(root/'path8/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Flow4','Flow8') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd9.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd9.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==11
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsProj4','Proj4')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsProj4'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')




if __name__=='__main__':guards();mathchecks();bvi();ctc();timing();impact9.investigate(False);audit9.calc(False);measure9.compute(False);kernel9.run(False)
