from scope import *
lib=proj/'source/Lib';origin=v3/'HHI/source/Lib'
def get(f):return (origin/f).read_text()
def edit(f,s):put(lib/f,s)
f='CommonLib/TypeDef.h';t=get(f)
t=t[:t.index('// N1-V3.') if '// N1-V3.'in t else t.index('// N1-V3:')]+'''// N1-V4 SplitFlag. 0: retrained Current. XYZ: model X, background Y, FHA mask Z.
// X=1 8-bit; 2 4-bit same total bytes; 3 4-bit same addresses;
// 4 4-bit same weight bytes; 5 large forest; 6 frozen V3 control.
// Y=0 standalone; 1 SPRVJ SplitFlag only; 2 SPRVJ; 3 SPV; 4 SP.
// Z=1 residual/frequency, 2 history, 4 probability states (bit mask).
#ifndef JVET_BJUT_ATG_N1
#define JVET_BJUT_ATG_N1 227
#endif
#if JVET_BJUT_ATG_N1 < 0 || JVET_BJUT_ATG_N1 > 640
#error Invalid N1-V4 experiment mode
#endif

'''+t[t.index('#ifndef ENABLE_TRACING',t.index('// N1-V3')):]
edit(f,t)
f='CommonLib/N1Input.h'
edit(f,'''#pragma once
#include <cstdint>
namespace n1 {
constexpr int D=224;
constexpr bool valid(unsigned id){
 switch(id){
 '''+'\n '.join('case '+str(i)+':'for i in modes)+'''
  return true;
 default:return false;
 }
}
static_assert(!JVET_BJUT_ATG_N1||valid(JVET_BJUT_ATG_N1),"Unsupported N1-V4 mode");
constexpr unsigned sources(unsigned code){
 const unsigned b=code/10%10;
 return !b?0:(b<3?31:b==3?11:3);
}
struct Input {mutable uint8_t x[D]; unsigned mode; unsigned active;unsigned experiment;};
unsigned predict(const Input&,unsigned,unsigned);
#ifdef N1_CAPTURE
void record(const Input&,unsigned,unsigned,unsigned);
#endif
void additional(const Input&,unsigned,unsigned,uint64_t,int,int,int,int);
}
''')
f='CommonLib/N1API.h';edit(f,get(f).replace('void stamp','void frequency(Input&,const CodingStructure&,const Partitioner&,const CodingUnit*,const CodingUnit*);\nvoid stamp'))
for enc in (False,True):
 side='Encoder'if enc else'Decoder';role='Writer'if enc else'Reader';prefix=side+'Lib/'
 f=prefix+'VLC'+role+'.cpp'
 t=get(f).replace('0x9100','0x9800').replace('N1-V3','N1-V4').replace('n1_v3_id','n1_v4_id')
 t=t.replace('pcSPS->n1Mode>64','!n1::valid(pcSPS->n1Mode)').replace('uiCode<=0x9800 || uiCode>0x9140','uiCode<=0x9800 || !n1::valid(uiCode-0x9800)').replace('pcSPS->n1Mode=31;','pcSPS->n1Mode=227;')
 j=t.index('\n',t.index('#include "'))+1
 t=t[:j]+'#if JVET_BJUT_ATG_N1\n#include "CommonLib/N1Input.h"\n#endif\n'+t[j:];edit(f,t)
 f=prefix+'Bin'+side+'.h';t=get(f)
 t=replace(t,'  ~Bin'+side+'Base() {}','''#if JVET_BJUT_ATG_N1
  uint64_t sfHistory=0;
  bool sfKeep=false;
  void sfObserve(unsigned c,unsigned y){
    if(sfKeep)sfHistory=(sfHistory<<16)|(2+2*c+y);
  }
#endif
  ~Bin'''+side+'Base() {}')
 edit(f,t)
 f=prefix+'Bin'+side+'.cpp';t=get(f)
 t=replace(t,'void Bin'+side+'Base::start()\n{','void Bin'+side+'Base::start()\n{\n#if JVET_BJUT_ATG_N1\n  sfHistory=0;\n#endif')
 if enc:t=replace(t,'void BinEncoderBase::restart()\n{','void BinEncoderBase::restart()\n{\n#if JVET_BJUT_ATG_N1\n  sfHistory=0;\n#endif')
 assert t.count('  probModel.update(bin);')==2
 t=t.replace('  probModel.update(bin);','#if JVET_BJUT_ATG_N1\n  sfObserve(ctxId,bin);\n#endif\n  probModel.update(bin);')
 t=replace(t,'  const unsigned row=n1::predict(v,ctxId,raw);','''  if(ctxId<10 && (v.experiment%10&6)){
    auto a=probModel.getStateUsed(),b=probModel.getState();
    n1::additional(v,ctxId,raw,sfHistory,a.first,a.second,b.first,b.second);
  }
  const unsigned row=n1::predict(v,ctxId,raw);''');edit(f,t)
 f=prefix+'CABAC'+role+'.cpp';t=get(f)
 set0='if(m_binEncoder.isEncoding())static_cast<BinEncoder_Std&>(m_binEncoder)'if enc else'm_binDecoder'
 setter='  m_bin'+side+'.reset(qp, (int)sliceType);'
 t=replace(t,setter,setter+'\n#if JVET_BJUT_ATG_N1\n  '+set0+'.sfKeep=bool(slice.m_sps->n1Mode%10&2);\n#endif')
 t=t.replace('(cs.sps->n1Mode & 20u)','(n1::sources(cs.sps->n1Mode) & 20u)')
 t=replace(t,'  nv.mode = ','  nv.experiment = ')
 t=replace(t,'  bool n1Ready = false;', '  nv.mode=n1::sources(nv.experiment);\n  bool n1Ready = false;')
 t=replace(t,'    if (!nv.mode) return', '    if (!nv.experiment || (id>=10 && nv.experiment/10%10<2)) return')
 t=replace(t,'      n1Ready = true;', '''      if(id<10 && (nv.experiment%10&1)){
        n1::frequency(nv,cs,partitioner,cuRestrictedLeft[ch],cuRestrictedAbove[ch]);
      }
      n1Ready = true;''')
 edit(f,t)
edit('CommonLib/N1Engine.inl',get('CommonLib/N1Engine.inl').replace('#ifdef N1_CAPTURE','#include "SplitInputs.inl"\n#ifdef N1_CAPTURE'))
put(cm/'SplitInputs.inl','''void frequency(Input&,const CodingStructure&,const Partitioner&,const CodingUnit*,const CodingUnit*){std::abort();}
void additional(const Input&,unsigned,unsigned,uint64_t,int,int,int,int){std::abort();}''')
put(cm/'N1Score.h','unsigned predict(const Input&,unsigned,unsigned){std::abort();}')
put(cm/'N1Models.inl','// Placeholder, collection only.\n')

