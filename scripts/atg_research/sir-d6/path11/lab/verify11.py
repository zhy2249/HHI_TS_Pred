from eleven import *
from fractions import Fraction as Q
import numpy as np,math
import seal11,aggregate11,rd11,measure11,audit11,trial11
take=tab11;dist=pub11;tb=tb11
def mathchecks():
 # A one-coordinate unit test for the fitted correction.
 def clip(x):return min(32767,max(-32768,x))
 def ru(v,b):return (v+(1<<(b-1)))//(1<<b)
 def row(q,step):
  x=512 if q==512 else q*2+1
  z=ru(x*(1024-x),4)*ru(355*step,4)
  if q==512:
   a=ru(abs(z),23)
   return 512 if not a else 255+(a+1)//2 if z>0 else 256-(a+1)//2
  return min(511,max(0,q+ru(z,24)))
 assert row(512,0)==512 and all(row(q,0)==q for q in range(513))
 acc=sum(ru(32*(1024*t-512),8)for t in (1,1,0,1))
 fast=clip(acc);slow=clip(acc);coef=clip(ru(fast*3072+slow*1024,9));step=ru(32*coef,8)
 assert (acc,fast,slow,coef,step,row(512,step))==(128,128,128,1024,128,258)
 print('example',acc,coef,step,row(512,step))
 # The regularized objective in a two-coordinate example, including suppression of redundant directions.
 H=[[Q(3),Q(1)],[Q(1),Q(2)]];g=[Q(2),Q(1)]
 x=[Q(3,5),Q(1,5)];dot=lambda a,b:sum(u*v for u,v in zip(a,b))
 assert [dot(h,x)for h in H]==g
 def f(w):return dot(g,w)-dot(w,[dot(h,w)for h in H])/2
 assert f(x)==Q(7,10) and f([Q(2,3),0])==Q(2,3)
 for i in range(-12,13):
  for j in range(-12,13):
   e=[Q(i,7),Q(j,7)];p=[x[k]+e[k]for k in range(2)]
   assert f(x)-f(p)==dot(e,[dot(h,e)for h in H])/2>=0
 print('625 projection examples, 513 identity rows')
def guards():
 z=pub11/'frozen.json';assert sha(z)=='c8cebb15003810bc3aa3b95e26e578d466f1ef485c9e250e6663b81bc3dfbca7'
 seal11.freeze();seal11.inspect_part('check')
 ref={(r['i'],r['label']):r for r in take('bvi_bits')}
 for v in take('verified_check'):
  t=ref[v['i'],v['label']]
  assert t['rowhash']==v['digest']and abs(float(t['nominal'])-float(v['cost']))<1e-4
 for k in ['train','select']:
  v=take('trace_'+k);old={x['i']:x for x in tab10('verified_'+k)if x['label']=='Scale8'}
  groups=by(v,lambda r:r['i']);assert set(groups)==set(old)
  for i,w in groups.items():
   a=old[i]
   assert all(r['digest']==a['digest']and r['cost']==a['cost'] for r in w)
   assert len(w)==98 and sum(int(r['n'])for r in w)==int(a['n'])and abs(sum(float(r['final'])for r in w)-float(a['cost']))<.001
  for r in take('filter_'+k):assert r['active']==old[r['i']]['active']
 for row in take('precision'):assert row['sha']==sha(work11/(row['tag']+'.dat'))
 trial11.test('quick',False);trial11.test('fused',False);trial11.test('trial',False)
 aggregate11.analyze(False)
 a={r['i']:r for r in tab10('fresh_0_13')if r['model']=='C16_0_13'}
 for i,v in by(take('sc_0_13'),lambda r:r['i']).items():
  assert v[0]['hash']==a[i]['hash'] and v[0]['cost']==a[i]['cost']
  assert co[i]['part']=='select'
  b=next(r for r in take('teacher_points')if r['i']==i)
  assert abs(100*(float(v[0]['cost'])-float(v[1]['cost']))/int(co[i]['bits'])-float(b['bits']))<1e-6
 for k in ('Pulse4','Pulse8'):
  j=np.load(work11/(k+'.npz'))
  assert j['g'].shape==(49,128)and j['h'].shape==(49,128,128)and np.isfinite(j['h']).all()
 assert not ({x['source']for x in tab11('panel')}&{r['source']for r in co.values()})
 print('development and holdout records, costs and frozen artifacts OK')


def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path10/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Scale8'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsScale8','Scale8')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsScale8','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path10/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix11.json').read_text())
 assert matrix['inputs']==sha(root/'path10/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Pulse4','Pulse8') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd11.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd11.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==15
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsScale8','Scale8')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsScale8'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')

if __name__=='__main__':
 guards();mathchecks();bvi();ctc();measure11.compute(False)
 if 'no-time'not in sys.argv:timing();audit11.calc(False)
