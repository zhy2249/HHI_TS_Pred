from law21 import *
def groups():
 q=np.fromstring((d5/'meta/role.txt').read_text(),sep=' ',dtype=int)
 assert len(q)==37 and q.max()==8
 end=np.array([9,9,9,10,10,11,12,12,13,13,14])
 return np.r_[q,end]
def sources():
 kinds='total reuse dual rich fast earlyDC fresh'.split()
 return [(s,1)for s in kinds]+[('total',2),('reuse',2),('dual',2)]
def solve_base(tr,k,f):
 g=options()[k]
 a=vectorize(tr,f,g,.08,1.,.003,0.)[0]
 b=vectorize(tr,f,g,.08,1.,.003,1.)[0]-a
 return a,b
def write():
 tr=load('train')
 payload=bytearray();tab=[]
 for i,(s,f) in enumerate(sources()):
  a,b=solve_base(tr,s,f)
  assert np.all(a[:,15::16]==-1)and np.all(b[:,15::16]==0)
  rec=np.stack([a,b]).astype('<f8').tobytes()
  tab.append(dict(idx=i,kind=s,feature=f,sha=hashlib.sha256(rec).hexdigest()))
  payload.extend(rec)
 save21('base',tab)
 with (work21/'tangent.base').open('wb')as h:h.write(groups().astype('u1').tobytes()+payload);h.flush();os.fsync(h.fileno())
 z=(lab21/'transfer21.cpp').read_text().split('struct Count{')[0]
 put(lab21/'record21.hpp','#pragma once\n'+z+'}\n')
if __name__=='__main__':write()
