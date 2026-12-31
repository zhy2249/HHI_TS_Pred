from twentyfour import *
import numpy as np
options=[('Axis24',2,0xd6b1,8),('Fold24',7,0xd6b2,13),('Band24',10,0xd6b3,18),('Joint24',18,0xd6b4,28)]
def weights(fi):
 w=np.fromfile(work24/'flat.int','<i2').reshape(24,48,3,16)[fi].astype(int)
 if fi==7:
  b=bytearray();ex=[]
  for q in w:
   exp=0
   for k,row in enumerate(q):
    shift=next(j for j in range(8)if np.max(row)<=7*(1<<j)and np.min(row)>=-8*(1<<j)and not (row% (1<<j)).any())
    exp+=shift<<(4*k)
    y=(row>>shift)+8;b.extend((y[::2]+16*y[1::2]).astype('u1').tobytes())
   ex.append(exp)
  return bytes(b)+np.array(ex,'<u2').tobytes()
 assert not (w%2).any()
 a=bytes((w[:,:2,:].transpose(0,2,1)//2+128).astype('u1').tobytes())
 if fi!=10:a+=(w[:,2,:]//2).astype('i1').tobytes()
 if fi>=10:
  t=2304+4096+2848+3072+7040
  base=(work23/'core42P.bin').read_bytes()
  a+=base[t+48+48*16:t+48+80*16]+base[t+24:t+40]
 return a
def deposit(file,data):
 if file.exists():assert file.read_bytes()==data
 else:
  with file.open('xb')as f:f.write(data);f.flush();os.fsync(f.fileno())
def pack(write=True):
 c=tab23('cards')[0]
 base=(work23/c['params']).read_bytes()
 pulse=(work23/(c['params']+'.pulse')).read_bytes()
 assert len(base)==27344
 t=2304+4096+2848+3072+7040
 x=base[t+1584:]
 path=np.fromfile(work24/'carrier.i16','<i2').reshape(4,24)[0]
 assert not path[8:16].any()
 fix=np.r_[path[:8],path[16:]].astype('<i2').tobytes()
 rows=[]
 for name,fi,code,method in options:
  orient=weights(fi);b=base[:t]+orient+fix+x[:1536+2176]+x[1536+2176+384:]
  assert len(b)==len(base)-1968+len(orient)+32
  file=work24/(name+'.bin');f=file.with_suffix('.bin.pulse')
  deposit(file,b);deposit(f,pulse)
  fixed=int(c['fixed'])-len(base)+len(b)-48*4
  rows.append(dict(name=name,code=hex(code),form=fi,variant=method,prior=c['prior'],syntax=c['syntax'],model=file.name,digest=sha(file),feedback=sha(f),orientation=len(orient),bank=len(b),calibration=272,path=32,odds=196,fixed=fixed))
 if write:save24('cards',rows)
 else:assert tab24('cards')==[{k:str(v)for k,v in q.items()}for q in rows]
 return rows
if __name__=='__main__':
 for x in pack():print(x['name'],x['bank'],x['orientation'],x['fixed'])
