from eleven import *
import low11,select11,pack11,numpy as np
def restore():
 for tag,src,key,off in [('Pulse8',select11,'S00',0),('Pulse4',low11,'B10',1)]:
  d=np.load(work11/(tag+'.npz'))
  G,H=d['g'],d['h'];assert H.shape==(49,128,128)and G.shape==(49,128)
  coef=[];layout=[]
  for t in range(49):
   w,b,n,_,_=max([src.optimize(G[t],H[t],.5,j,2)for j in [0,1]],key=lambda z:z[2])
   coef.append(w);layout.append(b);assert set(b).issubset({0,1})
  selectors=np.array(layout);vals=src.unpack(np.array(coef),selectors)
  x=np.clip(np.rint(vals*8192.*20/np.log(2.)),-32767,32767).astype('<i2')
  mask=np.sum(selectors*(1<<np.arange(16))[None,:],axis=1).astype('<u2')
  raw=x.tobytes()+np.repeat(mask,2).tobytes()
  entry=work11/(key+'.dat')
  if entry.exists():assert entry.read_bytes()==raw
  else:
   with entry.open('wb')as fd:fd.write(raw);fd.flush();os.fsync(fd.fileno())
  for b in [4,8]:
   y=pack11.compress(key,b);r=next(q for q in tab11('precision')if q['tag']==y['tag'])
   assert y['sha']==r['sha']
  print(tag,tag[-1],'profile, regenerated',y['total'],y['sha'])
if __name__=='__main__':restore()

