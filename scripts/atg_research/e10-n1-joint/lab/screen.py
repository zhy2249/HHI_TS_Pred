from data import *
TICK=math.log(2)/64
def collect():
 a=np.zeros((137,4,145,145));aux=[];keys=np.arange(144)
 for ix,k in enumerate(W0):
  stamp=path(k)/'audit.json'
  while not stamp.is_file():
   if 'Traceback' in (root/'log/capture').read_text():raise RuntimeError('capture')
   time.sleep(2)
  r=rd(stamp);s=matrix(k)
  assert sha(path(k)/'n1.dat')==r['data']
  tags=np.searchsorted([10,16,21],s['code']%2048,side='right')
  for j in range(4):
   g=int(j!=0);ixs=sorted(set.union(*banks0[g]));cols=pos[g][ixs];v=vals[ixs];i0=np.array(ixs)
   ids=np.where(tags==j)[0];assert len(ids)==int(r[roles[j]])
   if not len(ids):continue
   tick=np.array([math.log(2)/16 if j0<40 else 1/64 if j0<88 else TICK for j0 in ixs])
   block=np.zeros((len(ixs)+1,len(ixs)+1))
   for i in range(0,len(ids),6144):
    z=s[ids[i:i+6144]];raw=z['raw'].astype(float);y=(z['code']>>11).astype(float)
    x=z['adr'][:,cols]
    val=(v[np.arange(len(ixs)),x&63]-centers[ixs])*tick
    val[x==255]=0
    h=val[:,i0>=88].sum(1)
    p0=1/(1+(1023-2*raw)/(1+2*raw)*np.exp(-h))
    block[:-1,:-1]+=(val.T*(p0*(1-p0)))@val
    block[-1,:-1]+=val.T@(p0-y)
   a[ix,j][np.ix_(ixs+[144],ixs+[144])]=block
  aux.append(dict(index=ix,case=k,phase=r['role'],cfg=r['cfg'],events=len(s),**{roles[j]:r[roles[j]]for j in range(4)}))
  del s;cold(path(k)/'n1.dat')
  if ix%20==0:log('matrix',ix)
 write(tables/'corpus.csv',aux)
 np.save(root/'work/q.npy',a)
def vmask(m):
 a=np.zeros(144);a[list(m)]=1;return a
def load():
 global mats,ub
 x=np.load(root/'work/q.npy',mmap_mode='r');meta1=get('corpus')
 mats=[]
 for c in cfgs:
  z=[]
  for typ in ('screen','bvi_check'):
   pt=[j for j,r in enumerate(meta1)if r['cfg']==c and r['phase']==typ]
   w=1/np.sqrt(np.maximum(1024,[int(meta1[j]['events']) for j in pt]))
   tot=sum(w[j]*int(meta1[t]['events']) for j,t in enumerate(pt))
   z.append(np.einsum('n,nijk->ijk',w,x[pt])*(1e6/math.log(2)/tot))
  mats+=z
 mats=np.stack(mats)
 ub=np.mean(mats[[0,2]],axis=0)
def price(task,k):
 x=vmask(k)-vmask(banks0[int(task>0)][2])
 g=mats[:,task,:,:]
 return g[:,144,:144]@x+.5*((g[:,:144,:144]@x)*x).sum(1)
def rank(j,sub):
 h=mats[[0,2],j,:,:];x=np.stack([vmask(k)-vmask(banks0[int(j>0)][2])for k in sub])
 z=h[:,144,:144]@x.T+.5*((h[:,:144,:144]@x.T)*x.T).sum(axis=1)
 return .78*z.mean(0)+.22*z.max(0)
def beam(j,pool,s0,limit,rounds,width=3):
 s=sorted(pool);used={frozenset(s0)};front=[s0];out=[s0] if len(s0)<=limit else []
 for step in range(rounds):
  tries=[]
  for m in front:
   if len(m)>limit:opts=[(h,None)for h in sorted(m)]
   else:opts=itertools.product(sorted(m)+[None],sorted(pool-m)+[None])
   for h,t in opts:
    v=m-{h}|({t} if t!=None else set())
    if not v or len(v)>max(limit,len(m)-1) or frozenset(v)in used:continue
    used.add(frozenset(v));tries.append(v)
  if not tries:break
  z=rank(j,tries);keep=np.argsort(z,kind='stable')[:width]
  front=[tries[i] for i in keep]
  out += [k for k in front if len(k)<=limit]
 return out
def pool():
 load()
 info=[];screens=[]
 sf1=parse('A08 A09 A15')|(banks0[0][2]-parse('C12 C15 C21'))
 for j in range(4):
  A,B,C=banks0[int(j>0)]
  reg={}
  def add(m,scope):
   if not m:return
   k=keystr(m)
   if k in reg:return
   reg[k]=1
   z=price(j,m)
   info.append(dict(task=j,design=scope,n=len(m),wbytes=32*(len(m)+len(A&m)),trail=int(any(ntrail[q] for q in m)),key=k,lb=z[0],ra=z[2],vlb=z[1],vra=z[3],screen=.39*(z[0]+z[2])+.22*max(z[0],z[2])))
  for n0,k in [('C',C),('A',A),('B',B)]:add(k,n0)
  if j==0:add(sf1,'U6')
  clean={k for k in B if not ntrail[k]}
  for spec,domain in [('AC',A|C),('ALL',A|B|C),('BC',B|C),('EC',A|C|clean),('self',C)]:
   levels=([40,31,28,21,15,11]if j==0 else [34,26,23,17,12,8])
   for cost in levels:
    v=beam(j,domain,C,cost,max(0,len(C)-cost)+7,3)
    if not v:continue
    values=rank(j,v)
    for k in np.argsort(values,kind='stable')[:2]:add(v[k],spec+str(cost))
  for k in sorted(C):
   z=price(j,C-{k})
   screens.append(dict(task=j,omit=names[k],lb=z[0],ra=z[2],devlb=z[1],devra=z[3]))
  log('task',j,len(reg))
 write(tables/'independent_pool.csv',info);write(tables/'damage.csv',screens)
if __name__=='__main__':collect();pool()
