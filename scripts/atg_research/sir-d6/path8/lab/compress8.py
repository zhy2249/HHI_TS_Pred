from eight import *
import struct
methods={'Proj1':(7,1024,0xd658),'Proj4':(17,4096,0xd688)}
def encode(id):
 z=by([r for r in tab8('projections') if int(r['id'])==id],lambda r:int(r['role']))
 f=(work8/'directions.bin').read_bytes()
 masks=bytearray();n=0;h=0
 for t in range(50):
  q=z.get(t,[]);h|=len(q)<<(3*t)
  for r in q:
   k,l,w,b,c=map(int,(r['key'],r['layout'],r['weight'],r['offset'],r['n']))
   assert b==n;n+=c
   if l!=6:
    assert k<22 and 0<=l<6
    masks.append(6*k+l)
   else:
    j=k-22;assert 0<=j<8 and c==1
    a,u,p,v,x,y,g,m=struct.unpack_from('<4B4b',f,8*(8*t+j))
    if j<4:
     assert (a,p)==(u,v) and x<=0 and m==16+x and y==g==0
     masks.extend([160+a,(p<<5)-x])
    else:
     assert max(x,-y,-g,m)==16 and min(x,-y,-g,m)>=0
     signs=p+x*8-y*256-g*8192+m*262144
     masks.extend([192+a,(u<<3)|v]);masks.extend(signs.to_bytes(3,'little'))
   masks.append(w&255)
 return h.to_bytes(19,'little')+masks,n*2
def compress():
 for name,(j,cap,code)in methods.items():
  b,n=encode(j);assert n==cap
  x=work8/(name+'.dat')
  if x.is_file():assert x.read_bytes()==b
  else:
   with x.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
  print(name,hex(code),len(b),n,sha(x))
if __name__=='__main__':compress()
