from nine import *
import seal9,impact9,rd9,audit9,measure9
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
