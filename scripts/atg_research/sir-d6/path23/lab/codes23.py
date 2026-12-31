from trials23 import *
def code(k,kind='tri'):
 if kind=='tri':return k*(k+1)//2
 if kind=='log':return np.rint(1.54**k-1).astype(int).clip(0,255)
 if kind=='sqrt':return k*k
 if kind=='even':return k*8
 raise ValueError(kind)
def shrink(v,kind,a,b,offset):
 raw=np.frombuffer(v,dtype='u1').copy()
 rows=raw[:2350].reshape(47,50)
 for i,mul in enumerate([a,b]):
  table=code(np.arange(16),kind)*mul
  assert table.max()<=255
  w=rows[:,16+i*16:32+i*16]
  w[:]=table[np.argmin(abs(w.astype(float)[:,:,None]-table),2)]
 d=raw[2350:].view('i1')
 if not offset:d[:]=0
 else:d[:]=offset*np.clip(np.rint(d.astype(float)/offset),-8,7).astype('i1')
 return raw.tobytes()
def slim():
 _,m=initw();v=[];info=[]
 for idx,mode in [(14,0),(15,1),(3,0),(12,0)]:
  z=trace(idx,mode);assert len(z)==7
  for j in [0,6]:
   base=make(z[j],m[idx])
   for k,l,mul in [('tri',1,1),('tri',2,1),('tri',2,2),('sqrt',1,1),('even',1,1)]:
    env=shrink(base,k,l,mul,2 if mode==1 else 0)
    info.append(dict(id=len(v),basis=idx,mode=mode,epoch=j,law=k,fast=l,slow=mul,sha=hashlib.sha256(env).hexdigest()));v.append(env)
 write('slim',v);save23('slim',info)
if __name__=='__main__':slim()
