from eleven import *
import numpy as np
def module():
 s=(lab10/'flat10.hpp').read_text()
 s=s.replace('#include "sparse9.hpp"','#include "sparse9.hpp"\n#include "efficient11.hpp"')
 s=s.replace('template<bool Tiny,bool Pair>struct DirectEngine','template<bool Tiny,bool Pair,bool KeepBank>struct DirectEngine')
 s=s.replace(' fix3::Bank<38> bank;',' struct Empty11{void reset(){}};\n std::conditional_t<KeepBank,fix3::Bank<38>,Empty11> bank;\n __m256i xx{},ss{};')
 s=s.replace('auto p=_mm256_madd_epi16(x,d);','auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;')
 s=s.replace('  last=fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);','  if constexpr(KeepBank)last=fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);else last.step=tick;')
 s=s.replace('hist.finish(row,y);fix3::observe','hist.finish(row,y);if constexpr(KeepBank)fix3::observe')
 s=s.replace('template<bool Tiny,bool Pair,bool Large=true>struct Flat9: DirectEngine<Tiny,Pair>{','template<bool Tiny,bool KeepBank,int N,int B>struct Forecast11: DirectEngine<Tiny,false,KeepBank>{')
 s=s.replace('using Base=DirectEngine<Tiny,Pair>;','using Base=DirectEngine<Tiny,false,KeepBank>;')
 s=s.replace(' sparse9::Direct filter;', ' sparse9::Direct filter;\n forecast11::Learner11<N,B> adapt;')
 s=s.replace('  filter.reset();','  adapt.reset();filter.reset();')
 s=s.replace('  static_assert(!Pair);string tag=', '  string tag=')
 s=s.replace('  record=r;\n  return r;', '''  record=r;
  if(word.pass())return r;
  return adapt.project(t,r,e.role==37?0:fix3::scaleof(e.u),Base::correction,Base::stage,filter.shift,Base::last.step-Base::stage,inc,Base::xx,Base::ss);''')
 s=s.replace('  if(!word.pass())filter.write(row,record,y,hist.ongoing);','  if(!word.pass()){filter.write(row,record,y,hist.ongoing);adapt.observe(t,record,y);}')
 put(lab11/'joint11.hpp',s)
def table():
 for off in (0,1):
  weights=np.fromfile(work11/f'cost{off}.bin',dtype='f').reshape(11,49,2,32)
  for n,id in [(1,7),(2,4)]:
   v=np.clip(np.rint(weights[id,:,:,:16*n].astype(float)*8192*20/np.log(2.)),-32767,32767)
   fw=v.reshape(49,2,n,16).transpose(0,2,1,3).astype('i2')
   with (work11/f'L{off}{n}.dat').open('wb')as f:fw.tofile(f);f.flush();os.fsync(f.fileno())
if __name__=='__main__':module();table()

