from fourteen import *
from port12 import sub
def build():
 # compile-time switches. Keep the sign handling and PrismS except where excluded explicitly.
 z=(lab11/'fused_core.hpp').read_text()
 z=sub(z,('namespace edge7 {\nstruct DirectSlot9','''namespace edge7 {
enum Flag14 { DropWrite=1,DropRead=2,DropOnline=4,DropBank=8,DropRoute=16,DropMean=32,DropSpace=64,DropFinal=128,Blank=256,DropWord=512,DropNode=1024,DropLate=2048,DropMove=4096 };
struct DirectSlot9'''),('template<bool Tiny,bool Pair,bool KeepBank>struct DirectEngine', 'template<bool Tiny,bool Pair,bool KeepBank,int Flags>struct DirectEngine'),('template<bool Tiny,bool KeepBank,int N,int B>', 'template<bool Tiny,bool KeepBank,int N,int B,int Flags>'),('DirectEngine<Tiny,false,KeepBank>','DirectEngine<Tiny,false,KeepBank,Flags>'),('if(!s.w)return;', 'if(!s.w||(Flags&DropNode))return;'),('  auto x=_mm256_add_epi16(feed,','  if constexpr(Flags&DropWord)feed=_mm256_setzero_si256();\n  auto x=_mm256_add_epi16(feed,'),('  auto p=_mm256_madd_epi16(x,d);','  if constexpr(Flags&DropRead)d=_mm256_setzero_si256();\n  auto p=_mm256_madd_epi16(x,d);'),('  d=_mm256_add_epi16(d,_mm256_mulhrs_epi16','  if constexpr(!(Flags&DropMove))d=_mm256_add_epi16(d,_mm256_mulhrs_epi16'),('if(!hist.ongoing)net.write','if constexpr(!(Flags&DropWrite))if(!hist.ongoing)net.write'),('  int act=filter.read','  int act=(Flags&DropRoute)?0:filter.read'),('edge.begin<0>(s,map);','if constexpr(!(Flags&DropSpace))edge.begin<0>(s,map);'),('int inc=(t==37||t==38)?0:', 'int inc=(Flags&DropSpace||t==37||t==38)?0:'),('if(e.role!=37){','if(e.role!=37&&!(Flags&DropMean)){'),('if(word.pass())return r;', 'if(word.pass()||Flags&DropOnline)return r;'),('if(!word.pass()){filter.write(row,record,y,hist.ongoing);adapt.observe(t,record,y);}','if(!word.pass()){if constexpr(!(Flags&DropRoute))filter.write(row,record,y,hist.ongoing);if constexpr(!(Flags&DropOnline))adapt.observe(t,record,y);}'),('edge.push<0>(t,record,y);','if constexpr(!(Flags&DropSpace))edge.push<0>(t,record,y);'))
 put(lab14/'base14.hpp',z)
 z=sub((lab11/'pulse11.hpp').read_text(),('fused_core.hpp','base14.hpp'),('template<bool Lite>', 'template<bool Lite,int Flags=0>'),('Lite,!Lite,1,2>', 'Lite,!(Flags&DropBank),1,2,Flags>'),('Lite,false,!Lite>', 'Lite,false,!(Flags&DropBank),Flags>'))
 put(lab14/'history14.hpp',z)
 z=sub((lab12/'spatial12.hpp').read_text(),('pulse11.hpp','history14.hpp'),('template<bool Tiny>', 'template<bool Tiny,int Flags=0>'),('Decoder<Tiny>', 'Decoder<Tiny,Flags>'))
 put(lab14/'historysign14.hpp',z)
 z=sub((lab13/'prism13.hpp').read_text(),('spatial12.hpp','historysign14.hpp'),('template<bool History>', 'template<bool History,int Flags=0>'),('extension12::Large','extension12::Predictor<false,Flags>'),('if(e.role==37)return q;', 'if(e.role==37||Flags&edge7::DropFinal)return q;'))
 put(lab14/'cost14.hpp',z)
if __name__=='__main__':build()
