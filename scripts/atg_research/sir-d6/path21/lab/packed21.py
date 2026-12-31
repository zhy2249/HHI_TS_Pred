from lines21 import *
def fit21():
 y=original()
 slopes=np.arange(-32,32)
 lo=np.full((768,64),-128);hi=np.full_like(lo,127)
 for j in range(8):
  b=slopes*(2*j+1);L=32*(y[:,j,None]-3)-b
  lo=np.maximum(lo,np.where(y[:,j,None]==-5,-128,-((-L)//4)))
  hi=np.minimum(hi,np.where(y[:,j,None]==10,127,(L+31)//4))
 assert np.all((hi>=lo).any(1))
 # select a central solution, breaking ties by smaller slope
 score=np.where(lo<=hi,100*(hi-lo)-abs(slopes),-1000000)
 z=score.argmax(1);idx=np.arange(768)
 A=(lo[idx,z]+hi[idx,z]+1)//2;B=slopes[z]
 # saturated-constant rows use a flat, centered representative
 flat=np.ptp(y,axis=1)==0;A[flat]=8*(y[flat,0]-3)+4;B[flat]=0
 prod=4*A[:,None]+np.arange(1,16,2)*B[:,None]
 restored=np.clip(3+prod//32,-5,10)
 assert np.array_equal(y,restored)
 return np.stack([A,B],1).astype('i1'),np.sum(hi>=lo,axis=1)
def pack(dst=work21,write=True):
 code,choices=fit21();c=(work18/'Wave18.bin').read_bytes()
 i=7168+2848+4608+7040+1584
 raw=c[:i]+code.tobytes()+c[i+3072:]
 assert len(raw)==28112
 path=dst/'Line21.bin'
 if path.exists():assert path.read_bytes()==raw
 else:
  with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 arr=[dict(g=j//16,axis=j%16,a=int(a),b=int(b),choices=int(choices[j]),**{'k'+str(i):int(x)for i,x in enumerate(y)}) for j,((a,b),y)in enumerate(zip(code,original()))]
 if write:save21('pairs',arr)
 else:assert tab21('pairs')==[{k:str(v)for k,v in q.items()}for q in arr]
 print('all 6144 equal',sha(path),code.min(0),code.max(0),choices.min(),choices.max())
if __name__=='__main__':pack()
