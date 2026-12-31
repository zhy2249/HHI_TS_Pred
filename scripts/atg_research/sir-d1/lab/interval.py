from replacement import *
from struct import pack
def emit(variant,data):
 # A zero symbol (index zero) is kept separate. Bit zero is the true bin.
 pairs0=[np.vstack([[-1,-1],np.array(x[1:]).reshape((-1,2))]) for x in data]
 ids=[];signals=[];checks=[];promoted=[];reps=[]
 current=np.arange(1363,dtype='i4');n=1363
 for j,pair in enumerate(pairs0):
  # Equal answer pairs for both possible bin values. Preserve order of context identifiers.
  boundary=np.r_[True,np.any(pair[1:]!=pair[:-1],axis=1)]
  c=np.cumsum(boundary)-1;m=int(c.max())+1
  leaves=len(set(map(tuple,pair.tolist())))
  rep=np.flatnonzero(boundary)
  assert np.array_equal(pair[rep[c]],pair)
  if j==0:
   prior=boundary
   continue
  assert not np.any((~prior)&boundary)
  base=boundary[np.r_[True,current[1:]!=current[:-1]]]
  assert len(base)==n
  test=np.cumsum(base)-1
  assert np.array_equal(test[current],c)
  bits=lg(m);b=0;blob=bytearray()
  for x in range(0,n,32):
   word=sum(int(flag)<<i for i,flag in enumerate(base[x:x+32]))
   blob+=pack('<IH',word,b)
   for ix in range(min(32,n-x)):
    assert b+int(word&((2<<ix)-1)).bit_count()-1==test[x+ix]
   b+=word.bit_count()
  assert b==m
  signals.append(bytes(blob));reps.append(np.asarray(rep,dtype='<u2').tobytes())
  ids.append(dict(profile=variant,age=j+1,parents=n,groups=m,unordered=leaves,slots=bits+1,boundary_bytes=len(blob),direct_rep_bytes=len(reps[-1]),tight_bits=n+bits*((n+31)//32)+m*11))
  prior=boundary;current=c;n=m
  for b in [0,1]:
   z=np.arange(1,1363)*2+b
   for z0,v in zip(z,c[1:]):assert int(data[j][int(z0)-1])==int(data[j][2*int(rep[v])+b-1])
  checks.append(c)
 profile=b''.join(signals+reps);(meta/(variant+'-interval.dat')).write_bytes(profile)
 # Skip one or both transitions; only coarsen at a retained age.
 for mask in range(8):
  width=12;m=1363;groups=[1363];steps=bytes0=rank=0
  for j in range(3):
   if mask>>j&1:
    steps+=1;rank+=6*((m+31)//32);m=ids[j]['groups'];bytes0+=2*m
   width+=lg(m)+1
   groups.append(m)
  promoted.append(dict(profile=variant,mask=mask,levels=' '.join(str(j+2) for j in range(3)if mask>>j&1),groups=' '.join(map(str,groups)),slots=width,rank_bytes=rank,rep_bytes=bytes0,actual_B=rank+bytes0,updates=steps))
 return ids,promoted
def go():
 z=[];p=[]
 for name in ['both','D0','D2','D4','common']:
  a0=mixbase()if name=='both'else np.fromfile(meta/(name+'.dat'),dtype='<u2').reshape(4,-1)
  a,b=emit(name,a0);z+=a;p+=b
 save('boundaries',z);save('trade',p)
 for r in p:
  if r['profile']=='D4':print(*r.values())
if __name__=='__main__':go()
