from eight import *
import rd8,seal8,measure8,audit8,context_charge,factors8
import struct,itertools,hashlib
from fractions import Fraction as F
from compress8 import encode,methods
take=tab8;dist=pub8;tb=tb8
def controls():
 lock=dist/'frozen.json'
 assert sha(lock)=='aaf25d92b66b6cc4665250f0a000e710238c7397a20cbf425e045ac7e17504d8'
 assert sha(root/'SIR-D6-v3.md')=='ff010d23fb088450e3e0526abb1664f83db0758090046f1d5c3d68fb591fb9d5'
 for name,h in json.loads(lock.read_text())['files'].items():assert sha(root/name)==h,(name,h)
 assert sha(lock)==json.loads((dist/'matrix8.json').read_text())['pair']
 assert not ({q['source']for q in co.values()}&{q['source']for q in take('panel')})
 for part,n,m in (('train',77,19),('select',25,4),('check',35,6)):
  w=[q for q in co.values()if q['part']==part];assert len(w)==n and len(set(q['seq']for q in w))==m
  seal8.validate(part)
 assert len({q['seq']for q in co.values()})==29
 for k,(j,size,ident)in methods.items():
  raw,n=encode(j);assert raw==(work8/(k+'.dat')).read_bytes()and size==n
  assert int(next(r['identity']for r in take('catalog')if r['label']==k),16)==ident
 assert sum(int(q['cells4'])for q in take('supports'))==6452
 assert sum(int(q['eligible'])for q in take('supports'))==6423
 print('Verified group separation, hashes, packing and identities')
def exact():
 # A small rational test of weighted projection, signs, and rank-one updates.
 n=0
 for h in itertools.product((1,2,3,5),repeat=4):
  s=[1,-1,-1,1];r=[F(x,y)for x,y in zip(s,h)]
  for z in [[1,2,-1,3],[3,-2,4,-1],[2,0,5,3],[1,1,1,1]]:
   d=sum(a*b for a,b in zip(z,s));c=sum(F(1,x)for x in h)
   v=[d*q/c for q in r];b=[z0-x for z0,x in zip(z,v)]
   assert b[0]+b[3]==b[1]+b[2]
   for j,k in ((0,1),(0,2),(1,3),(2,3)):assert h[j]*v[j]+h[k]*v[k]==0
   assert sum(a0*(b0**2+c0**2)for a0,b0,c0 in zip(h,b,v))==sum(a0*b0**2 for a0,b0 in zip(h,z))
   assert sum(a0*b0**2 for a0,b0 in zip(h,v))==F(d*d)/c
   n+=1
 assert n==1024
 print('Weighted 2x2 rational examples',n)
def check_new():
 bb={(r['i'],r['label']):r for r in take('bvi_bits')}
 for q in take('match_check'):
  e=bb[q['i'],q['label']];assert q['digest']==e['rowhash'] and abs(float(e['nominal'])-float(q['cost']))<.0001
 for grp in by(take('ctx_points'),lambda r:r['i']).values():
  assert len(grp)==9
 for c in take('ctx_interaction'):assert abs(float(c['both'])-float(c['slow'])-float(c['offset'])-float(c['interaction']))<1.e-9
 for v in take('traffic'):assert v['read']==v['write'] and int(v['peak'])<=32767 and int(v['maxback'])<=10296
 print('BVI row digests, signed counters and state checks OK')

def bvi():
 x=take('bvi_bits');assert len(x)==175
 old={(r['i'],r['label']):r for r in read(root/'path7/tables/bvi_bits.csv')}
 ref={r['i']:r for r in read(root/'path2/tables/arithmetic.csv')if r['label']=='A4'}
 for i,vs in by(x,lambda z:z['i']).items():
  d={z['label']:z for z in vs};assert co[i]['part']=='check'and len(d)==5
  assert d['Current']['digest']==co[i]['source']and d['Current']['bits']==co[i]['bits']
  assert all(d[k]['digest']==old[i,k]['digest']for k in ['Current','567','Edge4'])
  for r in vs:
   for k,l in [('total','Current'),('vs567','567'),('vsA4','A4'),('vsEdge4','Edge4')]:
    anchor=d[l]if l!='A4'else ref[i]
    assert abs(100*(int(anchor['bits'])-int(r['bits']))/int(co[i]['bits'])-float(r[k]))<1e-9
 fields=['total','vs567','vsEdge4','vsA4','ideal']
 for r,b in zip(report(x,fields,['label']),take('bvi_charges'),strict=True):
  assert r['label']==b['label'] and r['cfg']==b['cfg']and all(abs(float(b[k])-r[k])<1e-8 for k in fields)
 print('BVI 175 arithmetic charges OK')

def ctc():
 a=take('ctc');old=read(root/'path7/tables/ctc.csv')
 assert len(a)==len(set((r['cid'],r['label'])for r in a))==308
 m={z['cid']:z for z in take('panel')};mt={r['cid']:r for r in take('match')}
 assert set(mt)==set(m) and len(m)==44
 matrix=json.loads((dist/'matrix8.json').read_text())
 assert matrix['inputs']==sha(root/'path7/tables/ctc.csv')and matrix['panel']==sha(tb/'panel.csv')
 for v in a:
  k=v['cid'];x=m[k];d=mt[k]
  assert v['case']==x['case'] and v['frames']==v['checked']==x['frames'] and v['events']==d['events']
  assert int(v['bits'])==round(float(v['rate'])*int(v['frames'])*1000/int(v['fps']))
  assert v['source']==x['source']and v['decoder']==matrix[v['label']]
  assert v['stream']==d[v['label']] if v['label'] in ('Proj1','Proj4') else v in old
  assert int(v['header'])in ([0]if v['label']=='Current'else [24,48])
 assert sum(int(v['frames'])for v in a)==9968
 assert sum(int(v['events'])for v in mt.values())==66076500
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),rd8.table(a,True)):
  for u,v in zip(take(tag),rows,strict=True):
   assert all(u[k]==v[k]for k in ('label','ref','cfg'))
   for k in rd8.components:assert abs(float(u[k])-v[k])<1e-9
 assert len(take('negative'))==10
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
  for key,base in [('timepct','Current'),('vs567','567'),('vsEdge4','Edge4')]:
   other,=[v for v in u if v['cid']==z['cid']and v['label']==base]
   assert abs(100*float(z['seconds'])/float(other['seconds'])-float(z[key]))<1e-8
 for z in take('time_summary'):
  for key in ('timepct','vs567','vsEdge4'):
   assert abs(mean(float(v[key])for v in u if v['label']==z['label'] and z['cfg']in ('all',v['cfg']))-float(z[key]))<1.e-8
 print('180 CPU records, 30 medians and timing ratios recomputed')



if __name__=='__main__':controls();exact();check_new();bvi();ctc();timing();context_charge.calc(False);factors8.metrics(False);measure8.compute(False);audit8.judge(False);audit8.intervention(False)
