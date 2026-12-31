from frame27 import *
from pack24 import deposit
plan=[('Twin27',14,7),('Cell27',15,12),('Joint27',16,22),('Pair27',17,27)]
def coding():
 tok,_=old();v=tok&511
 # The cut points follow existing syntax families. No decoder table for the interval test.
 left=(np.arange(1424)>=168)&(np.arange(1424)<1203)
 a,b=set(v[left]),set(v[~left])
 assert len(a)==242 and len(b)==244 and len(a&b)==102 and len(a|b)==384
 order=np.array(sorted(a-b)+sorted(a&b)+sorted(b-a))
 pref=np.where(left,0,128)
 ix=np.argsort(order)[v]-pref
 assert ix.min()==0 and ix.max()==255 and np.array_equal(order[ix+pref],v)
 meta=np.zeros(384,int);meta[v]=tok>>9
 assert np.array_equal((meta[v]<<9)|v,tok)
 return order,ix.astype('u1'),meta
def words(t,z):
 assert t.max()<(1<<z) and t.min()>=0
 return b''.join(sum(int(x)<<(z*j)for j,x in enumerate(row)).to_bytes(2*z,'little')for row in t)
def chunk(n):
 spec=tab27('reduced_plan')[n];K=int(spec['K']);bits=int(spec['method'][-1])
 ix,ids,oldmeta=coding()
 archive=np.load(work27/'reduced.npz')
 W,l,Q,alpha,L=[archive[str(n)+'_'+str(j)].astype(int)for j in range(5)]
 assert W.shape==(K,16,5)and l.shape==(384,)and (l<K).all()and Q.shape==L.shape==(384,16)
 m=oldmeta+(l<<7)
 read=words(L,bits);q=words(Q,4)
 g=bytearray(ids.tobytes())
 for j in ix:
  k=int(j)
  g+=int(m[k]).to_bytes(2,'little')+read[2*k*bits:2*(k+1)*bits]+q[8*k:8*k+8]
 for z in W:
  for j in (1,2,3,4):
   g+=z[:,j].astype('<i1'if j&1 else '<u1').tobytes()
 if bits==3:g+=alpha.astype('i1').tobytes()
 assert len(g)==1424+384*(10+2*bits)+K*(64+8*(bits==3))
 return bytes(g),K,bits
def create(save=True):
 parent=work26/'Wide26.bin';assert sha(parent)==tab26('cards')[1]['digest']
 x=parent.read_bytes();s=x[:4624];t=x[4624+12960:]
 prior=parent.with_suffix('.bin.pulse').read_bytes();assert len(x)==26464 and len(t)==8880
 proc=[];packed=[]
 for j,(name,index,n)in enumerate(plan):
  data,K,bits=chunk(n)
  file=work27/(name+'.bin');pulse=file.with_suffix('.bin.pulse')
  if save:deposit(file,s+data+t);deposit(pulse,prior)
  assert file.read_bytes()==s+data+t and prior==pulse.read_bytes()
  proc.append(dict(name=name,code=hex(0xd6e1+j),K=K,bits=bits,replay=index,model_id=n,model=file.name,digest=sha(file),feedback=sha(pulse),bank=file.stat().st_size,cells=len(data),fixed=44692-12960+len(data)))
  q=[v for v in tab27('pair')if int(v['model'])==index]
  overview=tab27('pair_plan')[index]
  assert overview['method']=='p11'and int(overview['desc'][1:])==n and len(q)==25
  for v in q:packed.append(dict(i=v['i'],label=name,digest=v['digest'],payload=v['payload'],cost=v['cost']))
 for k,v in [('cards',proc),('packed',packed)]:
  if save:save27(k,v)
  else:assert tab27(k)==[{a:str(b)for a,b in z.items()}for z in v]
 return proc
if __name__=='__main__':create()
