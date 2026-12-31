from twentynine import *
from pack24 import deposit
from make13 import stamp
import numpy as np,shlex
candidates=[('Lean29',1,0),('Core29',1,1),('Duo29',2,1)]
def pack(save=True):
 out=[]
 for j,(name,L,A) in enumerate(candidates):
  key='V%d6%d'%(L,A)
  s=work29/('R%de12.act'%(L%2));r=np.fromfile(s,'<i2').reshape(37,2,16)
  k=r[:,::-1,:8*L][:,:1+A].astype('<i2').tobytes()
  f=work29/(name+'.bin')
  raw=(work28/'Lite28.bin').read_bytes()+k
  if save:deposit(f,raw)
  assert f.read_bytes()==raw and len(k)==16*37*L*(1+A)
  out.append(dict(name=name,code=hex(0xd711+j),key=key,L=L,decay=A,file=f.name,digest=sha(f),base=14114,model=len(raw),feedback=len(k),routing=20,full=14114+20+len(raw),active=16*37*L,buf=16+16*37*L))
 if save:save29('cards',out)
 else:assert tab29('cards')==[{a:str(b)for a,b in z.items()}for z in out]
 return out
def build(host,r):
 name=r['name'];code=r['code'];base=work28/'same/Lite28';out=work29/name;out.mkdir(exist_ok=True,parents=True)
 h=Path(host).resolve();dec=h/'source/Lib/DecoderLib';cfg=h/'build/vscode-r/source'
 vlc=(base/'RouteVLC.cpp').read_text().replace('0xD6F4','0x%04X'%int(code,16)).replace('D6-28','D6-29').replace('Lite28',name).replace('D6-29-R2','D6-29-R1')
 put(out/'RouteVLC.cpp',vlc)
 x=(base/'RouteBin.cpp').read_text().replace('"sse28.hpp"','"wire29.hpp"')
 x=x.replace('static fwd28::Model model;','static wire29::Reader<%d,%d> model;'%(r['L'],r['decay'])).replace('fwd28::Carry','decltype(model)::Model')
 x=x.replace('0xd6f4',code).replace('D6-28','D6-29').replace('path28/work/Lite28.bin','path29/work/'+r['file']).replace('7783827563618779414ULL',stamp(work29/r['file']))
 x=x.replace('  const auto& response=stage2::model.get(ctxId);','''  const auto& response=stage2::model.fixed.get(ctxId);
  const unsigned g=e10::families[ctxId];
  static constexpr uint8_t fallback[20]={0,0,0,0,0,0,0,28,29,0,0,30,31,0,0,32,33,34,35,36};
  unsigned role=e10::fd2::partid(ctxId,unsigned(std::clamp(int(path.a.kind)-1,0,3)));
  if(role==20)role=(g==6||g==14)?20+e10::qTwoTask(g,ctxId):fallback[g];
  decltype(stage2::state)::Temporary temp;''')
 x=x.replace('stage2::state.predict(response,raw','stage2::state.predict(temp,role,stage2::model.rates[role],response,raw').replace('stage2::state.apply(response,bin,left);','stage2::state.commit(temp,role,response,bin,left);')
 assert 'stage2::state.commit' in x and 'role=e10' in x
 put(out/'RouteBin.cpp',x)
 put(out/'Ratio28.h',(base/'Ratio28.h').read_text())
 inc=['g++','-I'+str(lab29),'-I'+str(lab28),'-I'+str(lab24),'-I'+str(d5/'meta'),'-I'+str(dec)]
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
 t=(lab28/'replay28.cpp').read_text()
 t=t.replace('#include "one28.hpp"','#include "sse28.hpp"\n#include "wire29.hpp"').replace(' Unit28<256,16,0> Fork28;\n Unit28<256,16,1> Wide28;\n Unit28<128,16,1> Line28;', '\n'.join(' wire29::Wrapper<%d,%d> %s;'%(r['L'],r['decay'],r['name']) for r in cards))
 for src,d,r in zip(('Fork28','Wide28','Line28'),('0xd6f1','0xd6f2','0xd6f3'),cards):
  t=t.replace(src,r['name']).replace(d,r['code'])
  t=re.sub(' '+r['name']+r'\.weights.load\(path[^;]*;',f' {r["name"]}.weights.load(path+"/path29/work/{r["file"]}",{stamp(work29/r["file"])});',t)
 assert t.count('path29/work')==3
 if save:put(lab29/'replay29.cpp',t)
 else:assert (lab29/'replay29.cpp').read_text()==t
if __name__=='__main__':
 cards=pack();replay(cards);build29('replay29',['-w'])
 for r in cards:build(sys.argv[1],r)
