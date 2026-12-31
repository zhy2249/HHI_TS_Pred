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
