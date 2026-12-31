from thirtyfive import *
from make13 import stamp
from pack24 import deposit
from build33 import opts,link
import numpy as np
plans=[('Pool35',0,0xd761),('End35',1,0xd762),('Line35',2,0xd763)]
codes={65535:'Current',567:'567',0xd752:'Radius34',**{c:n for n,k,c in plans}}
def exe(n):return work35/n/('Read'+n)
def raw(k):return work35/'P16e1.bin'if k else work34/'R2p0.bin'
def generate(save=True):
 old=work34/'Radius34'
 def store(f,text):
  if save:put(f,text)
  assert f.read_text()==text
 cards=[]
 for tag,k,id in plans:
  model=raw(k).read_bytes()
  a=np.frombuffer(model[10522:],np.uint8).reshape(512,4)
  non=np.flatnonzero((a[384:448]!=136).any(1));assert len(non)==22 and (a[240:256]==136).all()
  lut=np.zeros(64,dtype='u1');lut[non]=np.arange(1,23)
  x=np.vstack((a[:241],a[384+non],a[448:],a[256:384]))
  for i in range(512):
   j=i if i<240 else 240 if i<256 else i+71 if i<384 else 240+int(lut[i-384])if i<448 else i-185
   assert np.array_equal(a[i],x[j])
  part=lambda k:model[k:k+14*16]+model[k+17*16:k+37*16]
  out=model[:9042]+part(9042)+(part(9634)if k==2 else model[9634:10226])+model[10226:10522]+lut.tobytes()+x.tobytes()
  if k==2:
   t=np.fromfile(work35/'fit.i16','<i2').reshape(-1,6,34)[21]
   a1=t[:,[24]+list(range(1,24))];delta=a1[1]-a1[0]
   assert np.all(a1==a1[0]+np.arange(6)[:,None]*delta)
   b=np.r_[a1[0],delta,t[:,[0,32,33]].flatten()]
   assert len(b)==66 and max(abs(b))<128
   out+=b.astype('i1').tobytes()
  assert len(out)==12406-48+18*(k==2)
  new=work35/(tag+'.bin')
  if save:deposit(new,out)
  assert new.read_bytes()==out
  folder=work35/tag
  if save:folder.mkdir(exist_ok=True)
  store(folder/'Ratio28.h',(old/'Ratio28.h').read_text())
  store(folder/'Basis35.h',(lab35/'basis35.hpp').read_text())
  src=(old/'RouteBin.cpp').read_text().replace('Basis34.h','Basis35.h').replace('basis34::Reader<4,4,0>',f'physical35::Reader<{k}>').replace('D6-34','D6-35').replace('0xd752',hex(id)).replace('path34/work/Radius34.bin','path35/work/'+tag+'.bin').replace(stamp(work34/'Radius34.bin'),stamp(new))
  i=src.index('  const auto& response=stage2::model.fixed.get(ctxId);');j=src.index('  uint32_t lpsRange=',i)
  src=src[:i]+'''  decltype(stage2::state)::Temporary temp;
  const unsigned row=stage2::state.fast(temp,stage2::model,ctxId,path,raw,probModel);
'''+src[j:]
  src=src.replace('stage2::state.commit(temp,role,response,bin,left);','stage2::state.post(temp,stage2::model,ctxId,row,bin);')
  assert 'stage2::state.post('in src and stamp(new)in src
  store(folder/'RouteBin.cpp',src)
  vlc=(old/'RouteVLC.cpp').read_text().replace('D6-34','D6-35').replace('Radius34',tag).replace('0xD752',f'0x{id:04X}')
  store(folder/'RouteVLC.cpp',vlc)
  cards.append(dict(label=tag,mode=k,signal=f'0x{id:04X}',source=sha(raw(k)),packed=sha(new),size=len(out),fixed=14134+len(out),tap=66 if k==2 else 0))
 if save:save35('cards',cards)
 assert tab35('cards')==[{k:str(v)for k,v in a.items()}for a in cards]
def build(host):
 generate()
 for n,k,c in plans:
  z=work35/n
  for b in ['RouteVLC','RouteBin']:
   subprocess.run(opts(host,'DecoderLib')+['-c',z/(b+'.cpp'),'-o',z/(b+'.o')],check=True)
  link(host,[work21/'Split21/Ctx.o',z/'RouteVLC.o',z/'RouteBin.o',work33/'Slim30_Small/Syntax.o'],exe(n))
  print(n,sha(exe(n)),flush=True)
if __name__=='__main__':build(sys.argv[1])
