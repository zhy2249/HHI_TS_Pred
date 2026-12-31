from tally28 import *
from pack24 import deposit
from raw28 import build
from make13 import stamp
plan=[('Fork28',1),('Wide28',3),('Line28',7),('Lite28',17)]
def codebook(z):
 id=int(z['id']);n=int(z['K']);d=int(z['width']);t=int(z['tied'])
 v=next(v for v in tab28('planned')if v['name']==z['name'])
 assert z['epoch']=='5'and n<=256 and d in (8,16) and n==int(v['K'])
 x,g=render(v,5,1);dm=x[:,24:].reshape(-1,2,3,16)
 K=np.load(work28/'seed.npz')['i'+str(n)]
 index=np.fromfile(work24/'Joint24.bin','<u2',count=1362,offset=6400)&511
 table=K[index].astype('u1')
 assert np.max(table)<n and not x[:,d:16].any()and not dm[:,:,:,d:].any()
 assert np.array_equal(np.fromfile(work28/'share.i16','<i2').reshape(-1,384,120)[id],x[K])
 m=2-t
 if t:assert np.array_equal(dm[:,0,[0,2],:],dm[:,1,[0,2],:])
 raw=np.hstack([x[:,:d],x[:,16:24],dm[:,:m,0,:d].reshape(n,-1),(dm[:,:,1,:d]//16).reshape(n,-1),dm[:,:m,2,:d].reshape(n,-1)])
 assert raw.shape==(n,int(v['row'])) and not (dm[:,:,1,:]%16).any()
 body=table.tobytes()+raw.astype('u1').tobytes()
 assert len(body)==int(v['bytes'])
 return body
def create(save=True):
 cards=[];packed=[]
 for j,(label,no) in enumerate(plan):
  spec=tab28('share_plan')[no]
  b=codebook(spec);q=work28/(label+'.bin')
  if save:deposit(q,b)
  assert q.read_bytes()==b
  cards.append(dict(name=label,code=hex(0xd6f1+j),source=spec['name'],id=no,K=spec['K'],width=spec['width'],early=spec['tied'],row=(len(b)-1362)//int(spec['K']),model=q.name,digest=sha(q),params=len(b),base=14114,fixed=14114+len(b),state=2*int(spec['width'])))
  fs=[u for u in tab28('share')if int(u['id'])==no and u['coarse']=='1']
  assert len(fs)==25
  for a in fs:packed.append(dict(i=a['i'],label=label,digest=a['digest'],payload=a['payload'],cost=a['cost']))
 for k,v in [('cards',cards),('packed',packed)]:
  if save:save28(k,v)
  else:assert tab28(k)==[{a:str(b)for a,b in z.items()}for z in v]
 return cards
def make(host,only):
 for r in create(False):
  if only and r['name']not in only:continue
  params=['-DROWS28='+r['K'],'-DWIDTH28='+r['width'],'-DLOCK28='+r['early']]
  visible=',32*std::min(1,int(path.a.inter))+std::clamp((int(path.a.qp)-64)/2,0,31),int(path.a.lw),int(path.a.lh),int(path.a.depth)'
  build(host,r['name'],int(r['code'],16),'one28.hpp',work28/r['model'],params,visible,',left')
if __name__=='__main__':
 if len(sys.argv)==1:create()
 else:make(sys.argv[1],sys.argv[2:])
