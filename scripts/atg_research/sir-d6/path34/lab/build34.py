from thirtyfour import *
from build33 import opts,link
from make13 import stamp
from pack24 import deposit
import numpy as np
import orbitpack34 as model
plans=[('Refit34',0,0xd751),('Radius34',2,0xd752),('Offset34',5,0xd753)]
codes={65535:'Current',567:'567',0xd721:'Slim30',**{p[2]:p[0]for p in plans}}
def exe(n):return work34/n/('Read'+n)
def generate(save=True):
 model.gen(False);model.pack(False)
 old=work33/'Slim30_Small'
 def store(v,c):
  if save:put(v,c)
  assert v.read_text()==c,str(v)
 cards=[]
 for label,mode,code in plans:
  name='R'+str(mode)+'p0';orig=work34/(name+'.bin')
  data=orig.read_bytes();a=np.frombuffer(data[10522:],'u1').reshape(512,4)
  non=np.flatnonzero((a[384:448]!=136).any(1));assert len(non)==22 and (a[240:256]==136).all()
  lut=np.zeros(64,dtype='u1');lut[non]=np.arange(1,23)
  x=np.vstack((a[:241],a[384+non],a[448:],a[256:384]))
  assert len(x)==455
  for i in range(512):
   j=i if i<240 else 240 if i<256 else i+71 if i<384 else 240+int(lut[i-384])if i<448 else i-185
   assert np.array_equal(a[i],x[j])
  out=data[:10522]+lut.tobytes()+x.tobytes()
  new=work34/(label+'.bin')
  if save:deposit(new,out)
  assert out==new.read_bytes()and len(out)==12406
  z=work34/label
  if save:z.mkdir(exist_ok=True)
  h=(lab33/'packednode33.hpp').read_text().replace('packednode33','basis34').replace('D6-30','D6-34')
  needle='    if constexpr(N==4)F=m.book.template read<1>(k);'
  extra=''
  if mode:
   extra='''    const int dx=std::clamp(3+int(a.x)-int(path.spectra[0]),0,7);
    const int dy=std::clamp(3+int(a.y)-int(path.spectra[1]),0,7);
    const unsigned pair=64+dx*8+dy;
'''
   if mode==2:extra+='''    k.v[2]=pair;
    int radial=std::min(3,std::max(0,int(a.x)+a.y-3)/2);
    k.v[3]=64+16*radial+4*std::min(3,int(a.nz)-1)+std::min(3,int(a.kind));
'''
   else:extra+='    k.v[3]=pair;\n'
  assert needle in h
  store(z/'Basis34.h',h.replace(needle,extra+needle))
  store(z/'Ratio28.h',(old/'Ratio28.h').read_text())
  src=(old/'RouteBin.cpp').read_text().replace('packednode33.hpp','Basis34.h').replace('packednode33::','basis34::').replace('D6-30','D6-34').replace('0xd721',hex(code)).replace('path33/work/Slim30.bin','path34/work/'+label+'.bin').replace(stamp(work33/'Slim30.bin'),stamp(new))
  assert src.count(stamp(new))==1
  store(z/'RouteBin.cpp',src)
  vlc=(work30/'Slim30/RouteVLC.cpp').read_text().replace('Slim30',label).replace('D6-30','D6-34').replace('0xD721',f'0x{code:04X}')
  store(z/'RouteVLC.cpp',vlc)
  cards.append(dict(label=label,key=name,signal=f'0x{code:04X}',mode=mode,raw=sha(orig),packed=sha(new),size=len(out),fixed=len(out)+14134,object=12432,live=640,all=1744))
 if save:save34('cards',cards)
 assert tab34('cards')==[{k:str(v)for k,v in r.items()}for r in cards]
 p0=(lab30/'replay30.cpp').read_text()
 body=p0[:p0.index('#include "joined24.hpp"')]+'#include "reader34.hpp"\n'
 body+=p0[p0.index('namespace replay23'):p0.index('struct Machine')]
 body+='''struct Machine{
 replay23::Tape tape;
 int scan=0;
 fieldwire::Wrapper<4,4,false> all[4];
 Machine(const string&path){
  all[0].weights.load(path+"/path30/work/Slim30.bin",4232266631994003532ULL);
'''
 for j,(n,mode,code)in enumerate(plans,1):
  f='R'+str(mode)+'p0.bin'
  body+=f'  all[{j}].mode={mode};all[{j}].weights.load(path+"/path34/work/{f}",{stamp(work34/f)});\n'
 body+=''' }
 void reset(unsigned,int){for(auto&p:all)p.reset();}
 void enter(unsigned index,int){scan=index;}
 static int choose(int code){if(code==0xd721)return 0;assert(code>=0xd751&&code<=0xd753);return code-0xd750;}
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;
  return tape.score23<1>(all[choose(method)],e,z,scan);
 }
 void update(int method,int y){if(method!=65535&&method!=567)all[choose(method)].commit(y);}
};
int main(int argc,char**argv){
 assert(argc==4);setup();
 int mid[6]={65535,567,0xd721,0xd751,0xd752,0xd753};
 Meta item;ifstream in("work/"+string(argv[1])+".txt");while(item.next(in)&&item.id!=stoi(argv[2])){}assert(in);
 Input f(item);Extra side(item);Machine m(".");m.tape.load(".",item,f,"path16/work/keys/"+studio17::pad(item.id));string stem=argv[3];
'''
 body+=p0[p0.index(' double score[7]'):].replace('[7]','[6]').replace('k<7;','k<6;').replace('if(id==0xd6b4)assert(m.a==m.direct.count.at(runs));else ','')
 store(lab34/'write34.cpp',body)
def build(host):
 generate()
 build34('write34',['-w'])
 for n,mode,code in plans:
  z=work34/n
  for b in ['RouteVLC','RouteBin']:
   subprocess.run(opts(host,'DecoderLib')+['-c',z/(b+'.cpp'),'-o',z/(b+'.o')],check=True)
  link(host,[work21/'Split21/Ctx.o',z/'RouteVLC.o',z/'RouteBin.o',work33/'Slim30_Small/Syntax.o'],exe(n))
  print(n,sha(exe(n)),flush=True)
if __name__=='__main__':build(sys.argv[1])
