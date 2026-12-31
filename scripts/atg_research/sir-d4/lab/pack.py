from metrics import *
import struct
rootpkg=root/'pkg';rootpkg.mkdir(exist_ok=True)
def power(x):
 m=1
 while 2*m<=abs(x)and m<512:m*=2
 if 2*abs(x)>=3*m and m<512:m*=2
 return (1 if x>0 else -1)*m if x else 0
def codeword(a):
 x=power(int(a))
 assert x
 return int(math.log2(abs(x)))+(16 if x<0 else 0)
def family(i):return int(targets[i]['unit'][1:])-1
def geom(idx,r):
 if idx<99:
  k,ex=idx//3,[3,7,11][idx%3]
  if k<15:
   sizes=[1362,1,8,4,8,8,1,1,16,8,8,16,5,8,3]
   return (k,ex,-1 if k==0 else r if k<13 else family(r)),sizes[k]
  return ((15 if k<24 else 16),ex,(k-15)%9),1
 if idx<173:return (17,[3,7][(idx-99)%2],(idx-99)//2),1
 if idx<191:return (18,[3,7][(idx-173)%2],(idx-173)//2),1
 k=(idx-191)//2;return (19+k,[7,11][(idx-191)%2],r),[3,16,16,8,16,24,16,16][k]
def writes(ix,owner,r):
 if ix==0:return True
 if ix in [13,14,15,16,18]:return owner==family(r)
 return owner==r
def weights(filename):
 it=iter((models/(filename+'.readers')).read_text().split())
 typ=next(it);n,s,fold=[int(next(it))for _ in range(3)]
 assert typ=='W' and n==256
 X=[]
 for j in range(37):
  assert next(it)=='W'and int(next(it))==j
  rows=[]
  for l in range(int(next(it))):
   k=int(next(it));pen=int(next(it));v=[int(next(it))for _ in range(256)]
   assert min(v)>=-18 and max(v)<=18
   rows.append((k,v))
  X.append(rows)
 assert next(it,None)==None
 return X
def coeff(fold,code):
 block=[s.split()for s in (models/'plus.kernel').read_text().splitlines() if s.startswith(f'{fold} {code} ')]
 assert len(block)==37
 d=[]
 for j,z0 in enumerate(block):
  n=int(z0[3]);assert int(z0[2])==j and len(z0)==4+n*2
  d.append([(int(z0[4+i*2]),codeword(int(z0[5+2*i]))) for i in range(n)])
 return d
def pack(nm,k,h,fold):
 rows=weights('joint'+str(fold));d=coeff(fold,k)
 buf=bytearray(b'SD4A')+bytes([h])+bytes(map(family,range(37)))
 offsets={};a0=0;instats=[];taps=[]
 for i in range(37):
  a=rows[i][:h];buf+=bytes([len(a),len(d[i])])
  for j,w in a:
   buf+=struct.pack('<H',j)
   for k0 in range(0,256,4):buf+=int(sum((w[k0+l]%64)<<(6*l) for l in range(4))).to_bytes(3,'little')
  for z,v in d[i]:
   buf+=bytes([z,v])
   idx,size=geom(z,i)
   if idx not in offsets:offsets[idx]=(a0,size);a0+=size
   taps.append(dict(mode=nm,target=targets[i]['key'],basis=z,channel=idx[0],exp=idx[1],writer=idx[2],sign=(-1 if v>=16 else 1),shift=v%16))
 for i in range(37):
  writes0=sum(writes(g,j,i)for g,h0,j in offsets)
  instats.append(dict(mode=nm,id=i,key=targets[i]['key'],static=min(h,len(rows[i])),dynamic=len(d[i]),updated=writes0))
 file=rootpkg/f'{nm}_{fold}.sd4';file.write_bytes(buf)
 n0=sum(t['static']for t in instats);n1=len(taps)
 assert len(buf)==116+n0*194+n1*2
 info=dict(mode=nm,fold=fold,static=n0,dynamic=n1,bytes=len(buf),tables_B=n0*192,values=a0,min_state_B=(17*a0+7)//8,SW_state_B=a0*4,banks=len(offsets),peak_writes=max(t['updated']for t in instats),sha=sha(file))
 return info,taps,instats
choices=[('B8','E8',8),('H16','E16',8),('L4','N4',4),('D8','D8',8),('S4','D4',4)]
if __name__=='__main__':
 packed=[];taps=[];stats=[]
 for n,k,h in choices:
  for j in [0,1,2,3,9]:
   q,x,s=pack(n,k,h,j);packed.append(q)
   if j==9:taps+=x;stats+=s;print(q)
 save('images',packed);save('coefficients',taps);save('gates',stats)

