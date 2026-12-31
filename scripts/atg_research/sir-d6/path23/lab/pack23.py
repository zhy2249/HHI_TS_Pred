from root23 import *
def compact(a):
 assert a.shape==(1536,)and np.max(a&1023)<512
 shift=a>>10
 assert np.min(shift)>=1 and np.max(shift)<=8
 q=((shift-1)<<9)+(a&511)
 pairs=q[::2].astype('u4')+(q[1::2].astype('u4')<<12)
 res=pairs.astype('<u4').view('u1').reshape(-1,4)[:,:3].copy().tobytes()
 assert len(res)==2304
 for j,old in enumerate(a):
  i=3*j//2
  x=(int.from_bytes(res[i:i+2],'little')>>(4*(j%2)))&4095
  assert (x&511)+((1+(x>>9))<<10)==old
 return res
def pack(idx,pack=True):
 spec=tab23('root_choices')[idx]
 assert int(spec['id'])==idx and int(spec['bias'])<=1
 data=(work23/'root.int').read_bytes()[idx*2640:(idx+1)*2640]
 assert hashlib.sha256(data).hexdigest()==spec['sha']and len(data)==2640
 p=np.frombuffer(data[:47*48],'u1').reshape(47,3,16)
 if spec['plan']=='eight':
  assert not p[:,1,[4,5,6,7,12,13,14,15]].any()
  p=p[:,:,[0,1,2,3,8,9,10,11]]
 controls=p.tobytes()
 old=(work21/'ctrl9.data').read_bytes()
 addr=np.frombuffer(old[:3072],'<u2')
 code=np.frombuffer(old[7168:10016],'<u2')
 assert (code&511).max()<384 and ((code>>9)&15).max()<=7
 off=np.frombuffer(data[-384:],'i1').astype(int)
 assert off.min()>=-8 and off.max()<8
 merged=((code&4095).astype(int)+((off[code&511]+8)<<12)).astype('<u2')
 assert np.array_equal(merged&4095,code&8191)
 slots=np.frombuffer(old[10016:14624],'u1').reshape(384,12)[:,:8]
 out=(compact(addr)if pack else addr.tobytes())+old[3072:7168]+merged.tobytes()+slots.tobytes()+old[14624:]
 assert len(out)==(27344 if pack else 28112)
 return out,controls
def write23(f,b):
 if f.exists():assert f.read_bytes()==b
 else:
  with f.open('xb')as h:h.write(b);h.flush();os.fsync(h.fileno())
def bank(idx,compressed):
 name='core'+str(idx)+('P'if compressed else 'U')+'.bin'
 b,m=pack(idx,compressed)
 write23(work23/name,b);write23(work23/(name+'.pulse'),m)
 return name
if __name__=='__main__':
 for k in sys.argv[1:]:
  for j in [0,1]:print(bank(int(k),j))
