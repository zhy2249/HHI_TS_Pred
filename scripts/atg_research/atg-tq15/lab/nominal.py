from rectangles import *
import ctypes as ct
LIB=ct.CDLL(str(root/'lab/lift15.so'));ref=LIB.score15;ref.restype=None
def chunks(A,s):
 n,h,w=A.shape
 return A.reshape(n,h//s,s,w//s,s).transpose(0,1,3,2,4).reshape(-1,s,s)
def inv(B,w,h,s):
 return B.reshape(-1,h//s,w//s,s,s).transpose(0,1,3,2,4).reshape(-1,h,w)
def moment(b,size,only,verify=False):
 count=np.zeros(11,'i8');P=np.zeros(len(b['u']),'i4');N=P.copy();G=P.copy()
 for k,pos,C,A,E in stack(b):
  if not only:C=E
  m,h,w=C.shape
  d=4 if size==8 and min(w,h)<8 else size
  if d==32:
   P[k]=evaluate(C,A,'triangle').flat[pos];N[k]=evaluate(abs(C),A,'triangle').flat[pos]
   continue
  U=chunks(C,d);B=chunks(abs(C),d)
  # product is only needed on missing entries
  W=(U@U.transpose(0,2,1))@U;V=(B@B.transpose(0,2,1))@B
  P[k]=inv(W,w,h,d).flat[pos];N[k]=inv(V,w,h,d).flat[pos]
  if verify:
   valid=np.zeros_like(C);valid.flat[pos]=(A.flat[pos]==0)
   eligible=chunks(valid,d)
   sg=np.ascontiguousarray(U,'i1');active=np.ascontiguousarray(eligible,'u1')
   starts=b['end']-b['L']
   scale=b['g'][np.flatnonzero((b['h'][b['u']]==h)&(b['wid'][b['u']]==w))]
   r=np.repeat(b['g'][starts[(b['h']==h)&(b['wid']==w)]],(w//d)*(h//d))
   shift=np.full(len(r),12,'i4');raw=np.rint(4096*r).astype('i4')
   assert np.array_equal(np.ldexp(raw.astype(float),-shift),r)
   z=np.zeros(sg.shape,'i4');y=z.copy()
   ref(len(U),d,*[ct.c_void_p(t.ctypes.data)for t in (sg,active,raw,shift,z,y,count)])
   assert np.array_equal(z,W*active)
   G[k]=inv(y,w,h,d).flat[pos]
   # Orbit witness: flip just one EP row and recompute; other rows' requested zeros stay unchanged.
   u=U.copy();u[:,0]*=-1;r0=W.copy();r0[:,0]*=-1
   assert np.array_equal((u@u.transpose(0,2,1))@u,r0)
 P[b['o']!=0]=0;N[b['o']!=0]=0
 assert (abs(P)<=N).all()and np.all((P-N)%2==0)
 return P,N,G,count
def correction(b,P,N,scale,form):
 a=np.minimum(64,abs(P)*scale)
 if form=='root':
  a=np.minimum(64,(abs(P)*scale)>>np.floor(np.log2(np.maximum(1,N))/2).astype(int))
 return np.sign(P)*np.floor((a*b['g']+128)/256)
def score(b,dx):
 g=b['w']*dx;q=b['p'][b['u']]==0
 v=[g@(2*b[k]-dx)for k in ('raw','err','post')]
 return dict(raw=v[0],local0=v[1],post=v[2],first=g[q]@(2*b['err'][q]-dx[q]),power=g@dx,hits=int(np.sum(dx!=0)),tus=len(np.unique(b['u'][dx!=0])))
def fixed(i):
 b=batch(i);z=[];stats={};ex=[];checks=[]
 for name,d,mode,k,only in [('R8',8,'direct',2,True),('R4',4,'direct',3,True),('R32',32,'root',3,True),('R8all',8,'direct',2,False)]:
  p,n,g,w=moment(b,d,only,name=='R8')
  delta=correction(b,p,n,k,mode)
  if name=='R8':
   assert np.array_equal(delta,g)
   ident='tiles records zero live rowpairs intersection dot adds found written max'.split()
   stats=dict(i=i,case=row(i)['case'],blocks=len(b['L']),positions=len(g),**dict(zip(ident,w)))
   rev=-delta
   rng=np.random.default_rng(45000+i)
   random=rng.choice([-1,1],size=len(b['L']))[b['u']]*delta
   for key,dlt in [('anti',rev),('random',random)]:
    z.append(dict(i=i,tag=key,**score(b,dlt)))
   for mode0 in [0,1]:
    h=b['I'][b['u']]==mode0
    z.append(dict(i=i,tag='intra'if mode0 else'inter',**score(b,delta*h)))
   for idx in np.flatnonzero(delta)[:4]:
    ex.append(dict(i=i,tu=b['u'][idx],fr=b['p'][b['u'][idx]],j=b['j'][idx],p=p[idx],n=n[idx],g=b['g'][idx],dx=delta[idx],error=b['err'][idx],post=b['post'][idx],local0=b['w'][idx]*delta[idx]*(2*b['err'][idx]-delta[idx])))
   for strength in (0,1,2,3,4,6,8,12):
    checks.append(dict(i=i,strength=strength,**score(b,correction(b,p,n,strength,'direct'))))
  z.append(dict(i=i,tag=name,**score(b,delta)))
 return z,stats,ex,checks
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:r=list(pool.map(fixed,ids()))
 s=sum([q[0]for q in r],[])
 write('r8',s);write('work',[q[1]for q in r]);write('samples',sum([q[2]for q in r],[]));reg=sum([q[3]for q in r],[]);write('scale',reg)
 for i in ids():
  use=[x for x in reg if row(x['i'])['title']!=row(i)['title']]
  def target(k):return min(np.mean([x[j]for x in use if x['strength']==k])for j in ['local0','post'])
  a=max((0,1,2,3,4,6,8,12),key=target)
  q=next(x for x in reg if x['i']==i and x['strength']==a)
  s.append(dict(i=i,tag='hold',**{k:v for k,v in q.items() if k not in ('i','strength')}))
 write('r8',s);a=average(s,'rmean',['tag'],['local0','raw','post','first','power','hits','tus'])
 for x in a:
  if x['tag'] in ['R8','R4','R32','hold']and x['split']in ('LB8','LB21','RA5','L26'):
   print(x['split'],x['tag'],np.round([x[k]for k in ['local0','raw','post','power','hits']],7))
