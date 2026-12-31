from sparseprice20 import *
def coords():
 raw=np.fromfile(work16/'Z4.data',dtype='i1').reshape(354,64).astype(float)
 ids=np.zeros((354,64),int);bank=[]
 for g in range(20):
  pos=0;row=[]
  for t in spec:
   if int(t['g'])!=g:continue
   j=int(t['row']);bits=int(t['mask'])
   keys,index=np.unique(np.arange(64)&bits,return_inverse=True)
   ids[j]=pos+index;sl=slice(pos,pos+len(keys))
   x=raw[j,keys].copy()
   assert np.array_equal(x[index],raw[j]);pos=sl.stop
   row.append((t,sl,keys,index,x))
  bank.append(row)
 return ids,bank
def write():
 with (work20/'index.u16').open('wb')as f:
  f.write(coords()[0].astype('<u2').tobytes());f.flush();os.fsync(f.fileno())
if __name__=='__main__':write()
