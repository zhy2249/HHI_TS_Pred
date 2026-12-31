from project20 import *
def saveproj():
 orig=work20/'lower.npz'
 if orig.exists():raise RuntimeError('use existing lower moments')
 raw={}
 for k in ('train','select'):
  indices,U,_=mats(k)
  raw[k]=U.sum(0) if k=='train'else U
  raw[k+'_ids']=np.array([int(x)for x in indices],dtype=np.int16)
 with orig.open('xb')as f:np.savez_compressed(f,**raw);f.flush();os.fsync(f.fileno())
 with np.load(orig)as h:
  for k in raw:assert np.array_equal(h[k],raw[k])
 print(sha(orig),orig.stat().st_size)
if __name__=='__main__':saveproj()
