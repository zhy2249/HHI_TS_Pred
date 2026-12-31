from matrix9 import *
import struct
def bits9(t):
 if t==8:
  z=(work9/'D16_6_6.int').read_bytes()
  off=N//2+K//2
  return z[N//2:off]+z[off:off+16*K]
 data=np.fromfile(work9/'D16_6_6.bin',dtype=np.float32).reshape(-1,16)[:K,:].astype(np.float64)
 data[:1536]*=1024
 data[1536:]*=16*16/np.log(2.)
 power=np.maximum(0,np.minimum(7,np.ceil(np.log2(np.maximum(1.,abs(data).max(1)/7))))).astype(int)
 row=(np.clip(np.sign(data)*np.floor(abs(data)/(1<<power)[:,None]+.5),-7,7)+7).astype(np.uint8).reshape(-1)
 return np.uint8(power[::2]+16*power[1::2]).tobytes()+np.uint8(row[::2]+16*row[1::2]).tobytes()
tables=['D6_shift_2','D6_16_2']
def compress():
 z=(work9/'D16_6_6.int').read_bytes();tail=z[-(3072+4224+144*16):]
 for t in (8,4):
  prefix=bits9(t)
  for j,n in enumerate(tables):
   v=(work9/(n+'.pal')).read_bytes();b=prefix+v+tail
   path=work9/('F'+str(t)+str(j)+'.dat')
   if path.is_file():assert path.read_bytes()==b
   else:
    with path.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
   print(path.name,len(b),sha(path))
if __name__=='__main__':compress()
