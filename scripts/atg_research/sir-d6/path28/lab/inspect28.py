from twentyeight import *
from make13 import stamp
import shlex
def profile(host):
 h=Path(host);dec=h/'source/Lib/DecoderLib';cfg=h/'build/vscode-r/source';raw=work28/'same/Line28'
 flags=sum([shlex.split(x.split(' = ')[1])for x in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if x.startswith('CXX_')],[])
 t=work28/'inspect.cpp'
 put(t,'''#include "BinDecoder.h"
#include <iostream>
#define CM_TRAINER 1
#include "Ratio28.h"
#undef CM_TRAINER
#include "sse28.hpp"
template<int D,bool Tied,int K>void measure(const char* name){
 using Model=step28::Table<K,D,Tied>;
 using State=step28::Chain<D,Tied>;
 std::cout<<name<<','<<sizeof(e10::State)<<','<<sizeof(e10::Memory)<<','<<sizeof(e10::View)<<','<<sizeof(e10::Evidence)<<','<<sizeof(typename Model::Entry)<<','<<sizeof(Model)<<','<<sizeof(State)<<'\\\\n';
}
int main(){std::cout<<"label,base,memory,view,observations,entry,bank,live\\\\n";
 measure<16,false,256>("Fork28");measure<16,true,256>("Wide28");measure<16,true,128>("Line28");measure<8,true,160>("Lite28");}
'''.replace('\\\\n','\\n'))
 app=work28/'inspect'
 subprocess.run(['g++','-I'+str(lab28),'-I'+str(lab24),'-I'+str(raw),'-I'+str(dec),*flags,t,'-o',app],check=True)
 put(tb28/'layout.csv',subprocess.check_output([app],text=True))
 base=(dec/'BinDecoder.cpp').read_text()
 def ep(s):
  i=s.index('unsigned BinDecoderBase::decodeBinEP()')
  return s[i:s.index('template<class BinProbModel>',i)]
 notes=[]
 for q in tab28('cards'):
  n=q['name'];f=work28/'same'/n;z=(f/'RouteBin.cpp').read_text()
  assert ep(z)==ep(base)
  assert not any(x in z for x in ('snapshot','origin6::','stage2::bypass','stage2::commit','stage2::supply'))
  ob=subprocess.check_output(['nm','-CS',f/'RouteBin.o'],text=True)
  def size(name):return sum(int(l.split()[1],16)for l in ob.splitlines()if l.endswith(name))
  x,=[v for v in tab28('layout')if v['label']==n]
  assert size('stage2::model')==int(q['params'])==int(x['bank'])
  assert size('stage2::state')==int(q['state'])==int(x['live'])
  assert size('mapped24::odds')==196 and not size('::oddsRatio')
  assert not any(x in ob for x in ('stage2::bypass','stage2::commit','stage2::supply','origin6::','snapshot','sign12'))
  exe=f/('Read'+n);v=subprocess.check_output(['size','-A',exe],text=True)
  d={r.split()[0]:int(r.split()[1])for r in v.splitlines()if r.startswith('.')}
  notes.append(dict(label=n,bank=size('stage2::model'),live=size('stage2::state'),total=int(x['base'])+int(x['live']),odds=size('mapped24::odds'),code=d['.text'],ro=d['.rodata'],bss=d['.bss'],old_ep='same',app=sha(exe),obj=sha(f/'RouteBin.o'),cabac=hashlib.sha256(ep(z).encode()).hexdigest(),host=sha(dec/'BinDecoder.cpp')))
 save28('stock',notes)
 print((tb28/'layout.csv').read_text())
if __name__=='__main__':profile(sys.argv[1])
