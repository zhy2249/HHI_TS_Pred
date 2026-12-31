from length29 import *
from collections import defaultdict
from functools import lru_cache
@lru_cache(None)
def comb(a,b):return math.comb(a,b)
def header(K,d):
 if len(d)==0:return '0'
 def unsigned(X):return '0'*(X.bit_length()-1)+bin(X)[2:]
 n=len(d);g='1'+unsigned(n)
 index=sum(comb(t,j+1)for j,t in enumerate(sorted(d)))
 bits=(comb(K,n)-1).bit_length()
 assert index<comb(K,n)
 g+=bin(index)[2:].zfill(bits)if bits else ''
 for ix,q in sorted(d.items()):
  assert abs(q)in range(1,9);g+=unsigned(abs(q))+str(int(q<0))
 return g
def recover(K,g):
 if g=='0':return {}
 assert g[0]=='1';pos=1
 def read(n):
  nonlocal pos
  y=int(g[pos:pos+n],2)if n else 0;pos+=n
  return y
 def ue1():
  z=0
  while read(1)==0:z+=1
  return (1<<z)+read(z)
 n=ue1();assert 0<n<=K
 value=read((comb(K,n)-1).bit_length());assert value<comb(K,n)
 ids=[];hi=K
 for j in range(n,0,-1):
  lo=j-1
  while hi-lo>1:
   m=(lo+hi)//2
   if comb(m,j)<=value:lo=m
   else:hi=m
  ids.append(lo);value-=comb(lo,j);hi=lo
 assert not value
 out={}
 for i in ids[::-1]:
  m=ue1();out[i]=-m if read(1)else m
 assert pos==len(g)
 return out
def evaluate(save=True):
 rows=tab29('decision');terms=tab29('terms')
 pairs=defaultdict(dict);k0=lambda y:(y['i'],y['frame'],y['axis'],y['mode'])
 for u in terms:
  d=pairs[k0(u)];k=int(u['key']);assert k not in d;d[k]=int(u['delta'])
 ref={v['i']:v for v in tab28('packed')if v['label']=='Lite28'}
 assert len(rows)==sum(int(co[i]['frames'])for i in ref)*10==len(set(k0(y)for y in rows))
 for r in rows:
  k=width[int(r['mode'])];d=pairs[k0(r)]
  packet=header(k,d)
  assert d==recover(k,packet)and len(packet)==int(r['header'])and int(r['n'])==len(d)
 items=[]
 for (i,a,m),entries in by(rows,lambda y:(y['i'],y['axis'],y['mode'])).items():
  z=co[i];assert z['part']=='select'and len(entries)==int(z['frames'])
  total=lambda s:sum(float(r[s])for r in entries)
  assert total('base')==int(ref[i]['payload'])
  k=100/int(z['bits']);gain=total('base')-total('candidate')
  cost=total('header');pad=sum((int(r['header'])+7)//8*8 for r in entries)
  nop=sum(min(int(r['base']),int(r['candidate'])+int(r['header'])) for r in entries)
  items.append(dict(i=i,seq=z['seq'],qp=z['qp'],cfg=z['cfg'],axis=a,mode=m,ideal=total('ideal')*k,gross=gain*k,charged=cost*k,net=(gain-cost)*k,padded=(gain-pad)*k,same=total('net')*k,first=(float(entries[0]['base'])-float(entries[0]['candidate'])-float(entries[0]['header']))*k,nmods=total('n')/len(entries),fraction=100*sum(int(r['n'])>0 for r in entries)/len(entries)))
 v=report(items,'ideal gross charged net padded same first nmods fraction'.split(),['axis','mode'])
 for z in v:
  a=[u for u in items if all(z[k]==u[k]for k in ('axis','mode','cfg'))]
  z.update(wins=sum(r['net']>0 for r in a),losses=sum(r['padded']<=0 for r in a))
 for k,q in [('points',items),('summary',v)]:
  if save:save29(k,q)
  else:assert tab29(k)==[{a:str(b)for a,b in z.items()}for z in q]
 if save:
  for key,a in by(v,lambda r:(r['axis'],r['mode'])).items():
   print(*key,*[round(r[s],4)for s in ('ideal','gross','charged','net','padded','wins')for r in a])
 return v
if __name__=='__main__':evaluate()
