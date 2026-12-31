from seventeen import *
from port12 import sub
def gen():
 z=(lab16/'sum16.hpp').read_text()
 z=sub(z,('namespace fold16','namespace explore17'),('template<bool Lite>struct ArcCore{','template<bool Lite,int F>struct ArcCore{'),
 ('template<bool Lite>struct Arc:ArcCore<Lite>{','template<bool Lite,int F=0>struct Arc:ArcCore<Lite,F>{'),
 ('using Base=ArcCore<Lite>;', 'using Base=ArcCore<Lite,F>;using Base::xx;using Base::ss;using Base::stage;using Base::last;using Base::correction;using Base::residue;'),
 ('  last=addr14::project','  if constexpr(F&1)last={0,tick};else last=addr14::project'),('  int act=filter.read','  int act=(F&4)?0:filter.read'),('hist.finish(row,y);addr14::observe','hist.finish(row,y);if constexpr(!(F&1))addr14::observe'),
 ('  int inc=(t==37||t==38)?0:edge.read(t,map);','  int inc=(F&8||t==37||t==38)?0:edge.read(t,map);adv=inc;'),
 ('  if(e.role!=37){','  if(!(F&2)&&e.role!=37){'),
 ('  if(!writing){filter.write(row,record,y,hist.ongoing);adapt.observe(t,record,y);}', '  if(!writing){if constexpr(!(F&4))filter.write(row,record,y,hist.ongoing);if constexpr(!(F&16))adapt.observe(t,record,y);}'),
 ('  edge.push<0>(t,record,y);','  if constexpr(!(F&8))edge.push<0>(t,record,y);'),('enter(s);edge.begin<0>(s,map);','enter(s);if constexpr(!(F&8))edge.begin<0>(s,map);'),
 (' int token=0,amount=0,residue=0;', ' int token=0,amount=0,residue=0;'),
 (' inline int project(int q,int original,int inc){',''' int adv=0,predict=0,dynamic=0;
 __m256i low{},hidden{},stat{};
 inline int project(int q,int original,int inc){'''),
 ('  adapt.slots[0]=query;','  adapt.slots[0]=query;low=v;hidden=h;'),
 ('  auto table=_mm_loadu_si128((const __m128i*)Base::slot().prior);','  stat=X;auto table=_mm_loadu_si128((const __m128i*)Base::slot().prior);'),
 ('  int sum=sum11(_mm256_add_epi32(w,_mm256_sll_epi32(add,_mm_cvtsi32_si128(6+(Base::token>>13)))));','''  predict=(F&32)?0:sum11(_mm256_sll_epi32(add,_mm_cvtsi32_si128(6+(Base::token>>13))));
  dynamic=(F&16)?0:sum11(w);
  int sum=dynamic+predict;'''))
 put(lab17/'base17.hpp',z)
if __name__=='__main__':gen()
