from makelearn28 import *
def readout(q,epoch):
 n=int(q['K']);d=int(q['width']);t=int(q['tied']);name=q['name']
 f=work28/f'{name}_{epoch}.nn'
 x=np.fromfile(f,'<f4').reshape(n,120).astype(float)
 w=np.hstack([x[:,:16],x[:,112:]])
 v=x[:,16:112].reshape(-1,3,2,16)
 assert not w[:,d:16].any()and not v[:,:,:,d:].any()
 if t:assert np.array_equal(v[:,0,0],v[:,0,1])and np.array_equal(v[:,2,0],v[:,2,1])
 return w,v
def render(q,epoch,scale):
 w,v=readout(q,epoch)
 w[:,:16]/=scale;v[:,1:]*=scale
 x=np.rint(w*64/math.log(2))
 a=np.rint(v[:,0]*256)
 b=np.rint(v[:,1]*32)
 k=np.rint(v[:,2]*64)
 hit=sum(int(np.sum((u>127)|(u< -128))) for u in (x,b,k))
 B=np.concatenate([a.clip(0,255),b.clip(-128,127)*16,k.clip(-128,127)],2)
 t=np.concatenate([x.clip(-128,127),B.reshape(len(w),-1)],1)
 return t.astype('<i2'),hit
def run(tag='share',save=True):
 byK=np.load(work28/'seed.npz');plans=[];banks=[]
 for q in tab28('planned'):
  ix=byK['i'+q['K']]
  for e in (0,5):
   v,h=render(q,e,1)
   shape=dict(id=len(plans),name=q['name'],epoch=e,ar=1,scale=1,over=h,K=q['K'],width=q['width'],tied=q['tied'],bytes=q['bytes'])
   banks.append(v[ix]);plans.append(shape)
 if save:dump(tag,plans,banks)
 return plans,banks
if __name__=='__main__':run()
