from twentyfour import *
def generate():
 s=(lab23/'bank23.hpp').read_text()
 s='''#pragma once
#include "bank23.hpp"
#include "unit24.hpp"
namespace bank24 {
using namespace bank23;
template<int F>struct Data24:Source23<true>{
 static constexpr int Form=2;
'''+s[s.index(' uint16_t alias'):]
 s=s.replace(' U exp[48]{},rest[96][16]{};',' unit24::Directions<F> head;unit24::Path path;')
 s=s.replace(' U drift[48][8]{};','').replace('D6-23','D6-24')
 s=s[:s.index(' inline __m256i extra')]+s[s.index(' template<int Source>'):]
 s=s.replace('int pr=probability==512?512:2*probability+1;','').replace('64+64*y-((pr+8)>>4)','64+64*y-probability')
 s=s[:s.index('static_assert(sizeof(Data23')]+'''static_assert(sizeof(Data24<2>)==27712);
static_assert(sizeof(Data24<7>)==26656);
static_assert(sizeof(Data24<10>)==27472);
static_assert(sizeof(Data24<18>)==28240);
}
'''
 put(lab24/'bank24.hpp',s)
 s=(lab23/'link23.hpp').read_text().replace('bank23.hpp','bank24.hpp').replace('namespace link23','namespace link24').replace('using namespace bank23','using namespace bank24')
 s=s.replace('template<int Form,int Mode,bool Pack>struct ArcCore{','template<int F>struct ArcCore{\n int pathScore=0;')
 s=s.replace('Data23<Form,Pack> net;', 'Data24<F> net;')
 s=s[:s.index(' static inline int mergeRow(')]+s[s.index(' inline const Atom18& slot()'):]
 s=s[:s.index(' int correction=0')]+''' int stage=0;
'''+s[s.index(' struct Field:'):]
 s=s.replace('  shared=_mm256_setzero_si256();','  pathScore=0;shared=_mm256_setzero_si256();')
 s=re.sub(r'\be\.r\b','e.u',s)
 s=s.replace('  int delta=e.u-e.u;','')
 s=s.replace('grade=min(7,len(abs(delta)))+(delta<0?8:0);','grade=0;')
 s=s.replace('   int d=int(e.u)-e.u;word.grade=min(7,len(abs(d)))+8*(d<0);','   word.grade=0;')
 a=s.index('  for(int i=1;i<4;i++)d=');b=s.index('  auto p=_mm256_madd_epi16')
 s=s[:a]+'''  d=_mm256_add_epi16(d,net.head.evaluate(word.group,role==37?256:e.u,role==37?0:amount));
  if(word.kind)d=_mm256_add_epi16(d,projected);
'''+s[b:]
 s=s.replace('  int exact=_mm_cvtsi128_si32(a);int tick=',r'''  int exact=_mm_cvtsi128_si32(a);
  if(which(e)==1){
   if(hist.part==1)pathScore=net.path.derive(e,s,!repeat);
   if(hist.part<1||hist.part>7)throw runtime_error("D6-24 threshold");
   exact=net.path.pool(pathScore,hist.part,e.u,amount,exact);
  }
  int tick=''')
 s=s.replace('code3(word.r,delta)','unit24::interval(512,delta)').replace('mergeRow(e.u,nearest)','unit24::interval(e.u,nearest)')
 a=s.index('   int base=clamp');b=s.index('\n  }\n }\n};',a)
 s=s[:a]+'''   int v=clamp(addr14::rd(355*(z+4*stage),9),-128,128);
   int prob=role==37?32:unit24::memory(raw,z);
   net.template write<1>(state,word,feed,y,v,token&511,prob,role==37?0:secondary,0);'''+s[b:]
 s=s.replace('template<int W,int R,bool Var,bool Pack,bool Mean=true,int Form=2,int Mode=1>struct Engine:ArcCore<Form,Mode,Pack>{','template<int F,bool Mean=true>struct Engine:ArcCore<F>{').replace('using Base=ArcCore<Form,Mode,Pack>;','using Base=ArcCore<F>;').replace('root23::Live<W,R,Var>','root23::Live<16,1,true>')
 put(lab24/'link24.hpp',s)
 t=(lab23/'readout23.cpp').read_text().replace('link23.hpp','link24.hpp').replace('link23::Engine<WIDTH23,REPS23,VAR23,PACK23>','link24::Engine<FORM24>').replace('path23/work/','path24/work/').replace('VALUE23','VALUE24').replace('BASE23','BASE24').replace('CODE23','CODE24').replace('PULSE23','PULSE24').replace('D6-23','D6-24')
 t=t.replace('t.r=e10::oddsRow(u,(model->amount+194)>>2);','')
 put(lab24/'readout24.cpp',t)
if __name__=='__main__':generate()
