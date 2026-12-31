from eight import *
import numpy as np,struct
def recover():
 q=np.fromfile(work8/'s8.bin','f4').reshape(50,3,4,16)
 u=bytearray()
 for k in q[:,:2].reshape(-1,16):
  u.extend(struct.pack('<4B4b',*list(map(int,k[:4])),*list(np.rint(k[4:8]*16).astype(int))))
 return u
def estimate():
 import max8
 assert recover()==(work8/'directions.bin').read_bytes()
 max8.slots=np.array([4,8,8,16,16,64,1])
 a=np.fromfile(work8/'orthogonal.raw',np.float64).reshape(2,50,53,52).sum(0)
 b=np.fromfile(work8/'joint8.raw',np.float64).reshape(2,50,4,45,44).sum(0)
 assert np.max(abs(a[:,:44,:44]-b[:,0,:44,:]))<1.e-4
 assert np.max(abs(a[:,52,:44]-b[:,0,44,:]))<1.e-6
 h=a[:,:52];h=h+np.tril(h,-1).transpose(0,2,1)
 codes=np.concatenate((max8.layouts,np.full((50,8),6,int)),axis=1)
 rows=[];index=[];out=bytearray()
 for cap in (4,6):
  for span in [44,48,52]:
   opt=[max8.proposals(a[t,52,:span],h[t,:span,:span],codes[t,:span],2,cap)for t in range(50)]
   for cost in [256,1024,4096]:
    score,plan=max8.select(opt,cost)
    spec=[[]for t in range(50)];pos=0;directions=0;cycle=0;mid=len(index)
    for t,k,weights in plan:
     for slot,w in zip(k,weights):
      key=slot//2 if slot<44 else slot-22;l=int(codes[t,slot]);n=int(max8.slots[l])
      spec[t].append((key,l,int(w),pos))
      rows.append(dict(id=mid,cap=cap,span=span,budget=cost,role=t,key=key,layout=l,weight=w,offset=pos,n=n))
      pos+=n;directions+=int(key>=22);cycle+=int(key>=26)
    count=sum(len(q)for q in spec)
    index.append(dict(id=mid,cap=cap,span=span,budget=cost,used=2*pos,items=count,directions=directions,cycles=cycle,score=score))
    assert 2*pos<=cost
    for r in spec:
     out.extend(struct.pack('<H',len(r)))
     for line in (r+[(0,0,0,0)]*6)[:6]:out.extend(struct.pack('<BBhH',*line))
    print(mid,cap,span,cost,count,directions,cycle,round(score))
 with (work8/'projections.bin').open('wb')as f:f.write(out);f.flush();os.fsync(f.fileno())
 save8('projections',rows);save8('spaces',index)
if __name__=='__main__':estimate()
