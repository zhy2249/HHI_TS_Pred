from thirty import *
from make13 import stamp
from pack24 import deposit
import numpy as np,shlex
plans=[('Slim30','G2r3m15e6q8e4',4,4,0),('Byte30','G2r3m15e6q64e4',4,8,0),('Open30','G0r3m255e6q8e4',8,4,1)]
def pack(save=True):
 out=[];packed=[]
 div=lambda x:np.rint(x).astype(int)
 for j,(name,key,banks,bits,free)in enumerate(plans):
  t=np.fromfile(work30/(key+'.f32'),'<f4').astype(float)
  assert t.shape==(17016,)
  u=t[:888].reshape(37,3,8);c=t[888:9848].reshape(160,7,8)
  x=t[9848:].reshape(-1,8)[:64*(banks+4)]
  x=div(x*(8 if bits==4 else 64))
  def wr(z):assert z.min()>=-128 and z.max()<=127;return z.astype('i1').tobytes()
  if bits==4:
   assert x.min()>=-8 and x.max()<=7
   d=((x[:,:4]+8)+16*(x[:,4:]+8)).astype('u1').tobytes()
  else:d=wr(x)
  v=div(c*np.array([64/np.log(2),256,32,32,64,64/np.log(2),64])[None,:,None])
  assert v[:,1].min()>=0 and v[:,1].max()<=255
  v[:,1]=v[:,1].astype('u1').view('i1')
  rows=wr(v[:,[0,5,1,2,3,4]])
  b=(work29/'Lean29.bin').read_bytes()
  assert len(b)==9634
  slope=div(u[:,:2]*64/np.log(2));memory=v[:,6] if free else div(u[:,2]*64)
  bound=int(abs(v[:,0]).max()+abs(slope[:,0]).max()+3*abs(slope[:,1]).max())
  assert bound<500
  blob=b[:1362]+rows+b[9042:]+wr(slope)+wr(memory)+d
  target=work30/(name+'.bin')
  if save:deposit(target,blob)
  assert target.read_bytes()==blob
  expect=next(x for x in tab30('qat_cards')if x['name']==key)
  assert int(expect['total'])==len(blob)+14134
  out.append(dict(name=name,code=hex(0xd721+j),key=key,banks=banks,bits=bits,slot=free,vector=len(d),slope=slope.size,gate=memory.size,file=target.name,digest=sha(target),params=len(blob),base=14114,route=20,fixed=len(blob)+14134,state=608,bound=bound))
  for a in tab30('qat'):
   if a['label']==key and a['feedback']=='1':
    packed.append(dict(i=a['i'],label=name,digest=a['digest'],payload=a['payload'],cost=a['nominal']))
 assert len(packed)==75
 for n,u in [('cards',out),('packed',packed)]:
  if save:save30(n,u)
  else:assert tab30(n)==[{a:str(b)for a,b in z.items()}for z in u]
 return out
def build(host,r):
 name=r['name'];code=r['code'];base=work29/'Lean29';out=work30/name;out.mkdir(exist_ok=True,parents=True)
 h=Path(host).resolve();dec=h/'source/Lib/DecoderLib';cfg=h/'build/vscode-r/source'
 vlc=(base/'RouteVLC.cpp').read_text().replace('0xD711','0x%04X'%int(code,16)).replace('D6-29','D6-30').replace('Lean29',name)
 put(out/'RouteVLC.cpp',vlc)
 x=(base/'RouteBin.cpp').read_text().replace('"wire29.hpp"','"wire30.hpp"')
 x=x.replace('wire29::Reader<1,0>','united30::Reader<%d,%d,%d>'%(r['banks'],r['bits'],r['slot']))
 x=x.replace('0xd711',code).replace('D6-29','D6-30').replace('path29/work/Lean29.bin','path30/work/'+r['file']).replace(stamp(work29/'Lean29.bin'),stamp(work30/r['file']))
 i=x.index('  const unsigned row=stage2::state.predict');j=x.index('\n',i)
 x=x[:i]+'''  const int quality=32*std::min(1,int(path.a.inter))+std::clamp((int(path.a.qp)-64)/2,0,31);
  const auto key=united30::source<%d>(path,role,raw,quality);
  const unsigned row=stage2::state.predict(temp,role,stage2::model,ctxId,key,raw,left,right,quality,path.a.lw,path.a.lh,path.a.depth);'''%r['banks']+x[j:]
 assert 'stage2::state.commit' in x and 'role=e10'in x and stamp(work30/r['file'])in x
 put(out/'RouteBin.cpp',x);put(out/'Ratio28.h',(base/'Ratio28.h').read_text())
 inc=['g++','-I'+str(lab30),'-I'+str(lab29),'-I'+str(lab28),'-I'+str(lab24),'-I'+str(d5/'meta'),'-I'+str(dec)]
 if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 args=sum([shlex.split(v.split(' = ')[1])for v in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 assert '-march=native'not in args and '-msse4.1'in args
 objs=[work21/'Split21/Ctx.o']
 for stem in ['RouteVLC','RouteBin']:
  obj=out/(stem+'.o')
  subprocess.run(inc+args+['-c',out/(stem+'.cpp'),'-o',obj],check=True);objs.append(obj)
 dr=cfg/'App/DecoderApp'
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 app=out/('Read'+name);cmd[i+1]=app;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for f in [*objs[1:],app]:
  with f.open('rb')as stream:os.fsync(stream.fileno())
 print(name,sha(app),flush=True)
def replay(cards,save=True):
 t=(lab29/'replay29.cpp').read_text().replace('"wire29.hpp"','"wire30.hpp"\n#include "wire29.hpp"')
 for src,kind,r in zip(('Lean29','Core29','Duo29'),('1,0','1,1','2,1'),cards):
  t=t.replace('wire29::Wrapper<'+kind+'> '+src+';', 'united30::Wrapper<%d,%d,%d> %s;'%(r['banks'],r['bits'],r['slot'],src))
  t=t.replace(src,r['name']).replace(hex(0xd711+['Lean29','Core29','Duo29'].index(src)),r['code'])
  t=re.sub(' '+r['name']+r'\.weights.load\(path[^;]*;',f' {r["name"]}.weights.load(path+"/path30/work/{r["file"]}",{stamp(work30/r["file"])});',t)
 assert t.count('path30/work')==3 and t.count('united30::Wrapper')==3
 if save:put(lab30/'replay30.cpp',t)
 else:assert (lab30/'replay30.cpp').read_text()==t
if __name__=='__main__':
 cards=pack();replay(cards)
 build30('replay30',['-w'])
 for r in cards:build(sys.argv[1],r)
