from thirtyfour import *
from make13 import stamp
from pack24 import deposit
import numpy as np
def gen(save=True):
 a=(lab30/'sum30.hpp').read_text().replace('Banks==4||Banks==8','Banks>=4&&Banks<=8').replace('Sum30','SumOrbit')
 b=(lab30/'wire30.hpp').read_text().replace('#include "sum30.hpp"','#include "add34.hpp"\n#include "orbit34.hpp"').replace('namespace united30','namespace fieldwire').replace('delta30::Sum30','delta30::SumOrbit')
 b=b.replace(' int amount=0,secondary=0,id=-1,role=-1;', ' int mode=0;\n int amount=0,secondary=0,id=-1,role=-1;')
 b=b.replace('  }else key.coding(e.extra.sp','   orbit34::describe(key,t[2],t[3],t[4],t[5],t[8],t[12]);\n  }else key.coding(e.extra.sp')
 b=b.replace('  return memory.template predict<0>','  orbit34::map(key,mode);\n  return memory.template predict<1>')
 assert b.count('orbit34::map')==1 and b.count('orbit34::describe')==1
 for k,v in [('add34.hpp',a),('reader34.hpp',b)]:
  if save:put(lab34/k,v)
  assert (lab34/k).read_text()==v
def model(src,banks):
 t=np.fromfile(src,'<f4').astype(float)
 assert t.shape==(17016,)
 u=t[:888].reshape(37,3,8);c=t[888:9848].reshape(160,7,8)
 x=np.rint(t[9848:].reshape(-1,8)[:64*(banks+4)]*8).astype(int)
 assert x.min()>=-8 and x.max()<=7
 d=((x[:,:4]+8)+16*(x[:,4:]+8)).astype('u1').tobytes()
 v=np.rint(c*np.array([64/np.log(2),256,32,32,64,64/np.log(2),64])[None,:,None]).astype(int)
 assert v[:,1].min()>=0 and v[:,1].max()<=255
 v[:,1]=v[:,1].astype('u1').view('i1')
 b=(work29/'Lean29.bin').read_bytes()
 def wr(z):assert z.min()>=-128 and z.max()<=127;return z.astype('i1').tobytes()
 slope=np.rint(u[:,:2]*64/np.log(2)).astype(int)
 assert int(abs(v[:,0]).max()+abs(slope[:,0]).max()+3*abs(slope[:,1]).max())<500
 return b[:1362]+wr(v[:,[0,5,1,2,3,4]])+b[9042:]+wr(slope)+wr(np.rint(u[:,2]*64))+d
def pack(save=True):
 old=model(work30/'G2r3m15e6q8e4.f32',4);assert old==(work30/'Slim30.bin').read_bytes()
 rows=[]
 for k in [*range(9)]:
  b=4+(k==8);label='R'+str(k)
  for j in [0,1]:
   src=work34/f'{label}p{j}.f32'
   code=model(src,b);name=label+'p'+str(j);out=work34/(name+'.bin')
   if save:deposit(out,code)
   assert code==out.read_bytes()
   rows.append(dict(name=name,mode=k,phase=j,banks=b,src=sha(src),hash=sha(out),stamp=stamp(out)[:-3],bytes=len(code),fixed=14134+len(code)))
 if save:save34('orbit_cards',rows)
 assert tab34('orbit_cards')==[{k:str(v)for k,v in r.items()}for r in rows]
 return rows
if __name__=='__main__':
 gen()
 if 'gen'not in sys.argv:
  t=pack()
  q=sum([[str(z['mode']),z['name'],str(z['stamp'])]for z in t],[])
  subprocess.run([work34/'orbitcheck34',*q],check=True)
