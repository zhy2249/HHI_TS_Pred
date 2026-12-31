from core import *
src=proj/'source/Lib';cm=src/'CommonLib'
def put0(f,s):put(cm/f,s)
def read0(f):return (root/'m1/source/Lib/CommonLib'/f).read_text()
def new():
 assert sha(p/'e10-mixed/source.zip')=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 shutil.copytree(root/'m1/source',proj/'source',dirs_exist_ok=True)
 shutil.copy2(p/'e10-ma1/builds/3/Makefile',proj/'Makefile')
 a=read0('TypeDef.h');a=a[:a.index('// E10-M1.')] + '''// ER1. 0 retrained Current, 2x R2, 3x R3, 4x R2 without new temporal data.
// x=1..6 N1..N6 or x=7 the six-task union. Single profile for LB/RA.
#ifndef JVET_BJUT_ATG_ER
#define JVET_BJUT_ATG_ER 37
#endif
#if JVET_BJUT_ATG_ER && (JVET_BJUT_ATG_ER/10 < 2 || JVET_BJUT_ATG_ER/10 > 4 || JVET_BJUT_ATG_ER%10 < 1 || JVET_BJUT_ATG_ER%10 > 7)
#error Invalid ER1 mode
#endif
#define JVET_BJUT_ATG_E10 (JVET_BJUT_ATG_ER ? 3 : 0)
''' +a[a.index('#if JVET_BJUT_ATG_E10 <'):]
 put0('TypeDef.h',a)
 a=read0('CommonDef.h');a=a[:a.index('constexpr unsigned limit = 3;')]+'''constexpr unsigned limit=47;
constexpr const char *revision="ER1";
constexpr bool allowed(unsigned v){return v>=21&&v<=47&&v%10>=1&&v%10<=7;}
constexpr unsigned code(unsigned m){return allowed(m)?0xe600u+m:0u;}
constexpr unsigned fromCode(unsigned id){return id>0xe600&&allowed(id-0xe600)?id-0xe600:0u;}
constexpr int encoderMode(){return JVET_BJUT_ATG_ER;}
extern const uint16_t acquisition[48];
'''+a[a.index('enum Inputs : unsigned {P=1'):]
 a=replace(a,'return m == profile && (inputs & flags) != 0;','return m && (acquisition[m]&flags)!=0;')
 put0('CommonDef.h',a)
 a=read0('Contexts.h');i=a.rindex('struct State\n{')
 trail=a[a.index('struct Trail{'):a.index('struct State\n{\n  Trail trail')]
 a=a[:i]+trail+'''inline unsigned target(unsigned g) {
  switch(g){case 0:case 1:return 1;case 2:return 2;case 3:case 4:case 5:return 6;
    case 9:return 3;case 10:return 4;case 13:return 5;default:return 0;}
}
struct State
{
  Trail trail{};
  uint16_t extra[16]{};
  int16_t drift[20]{};
'''+a[i+len('struct State\n{'):]
 a=replace(a,'    if (g == 12) return raw;', '''    const unsigned t=target(g);
    if (!t || (mode%10!=7 && t!=mode%10)) return raw;''')
 a=replace(a,'    memory.observe(c, r, y);','''    if (uses(mode,H)){
      trail.see(c,r,y,memory.tick);
      const unsigned f=families[c];
      drift[f]=int16_t(std::clamp(int(drift[f])*7/8+512*int(y)-int(r),-2047,2047));
      memory.observe(c,r,y);
    }else{++memory.tick;}''')
 put0('Contexts.h',a)
 a=read0('ContextModelling.cpp')
 change='  splitView(s,cs,part,canSpl,left,above);\n  if (uses(s.mode,S|F|P))readNeighbours(s.evidence,left,above,cs,part);'
 assert a.count(change)==1
 a=a.replace(change,change+'''
  auto *x=s.extra;
  std::fill_n(x,16,uint16_t(0));
  const auto &stack=part.getPartStack();
  if(stack.size()>1) {
    x[0]=unsigned(stack[stack.size()-2].split)+1;
    x[1]=stack[stack.size()-2].idx+1;
  }
  x[2]=part.currPartIdx()?unsigned(part.currPartLevel().firstSubPartSplit)+1:0;
  x[3]=part.currMtDepth;
  for(int j=0;j<2;j++){
    const auto *n=j?above:left;
    if(!n)continue;
    if(uses(s.mode,S)){
      x[4+2*j]=!CU::isInter(*n)?1:n->affine?2:n->geoFlag?3:n->mmvdMergeFlag?4:n->bmMergeFlag?5:6;
      if(CU::isInter(*n)&&n->mergeFlag&&!n->geoFlag&&!n->affine&&!n->mmvdMergeFlag)x[5+2*j]=1+std::min(int(n->mergeIdx),15);
    }
    if(!uses(s.mode,F)||n->skip||!n->firstTU||CU::isPLT(*n)) continue;
    const auto&tu=*n->firstTU;auto id=tu.blocks[COMP_Y].valid()?COMP_Y:COMP_Cb;
    const auto&r=tu.blocks[id];
    if(!r.valid()||!TU::getCbf(tu,id)||tu.mtsIdx[id]==MtsType::SKIP||unsigned(tu.lastPos[id])>=r.area())continue;
    const auto &q=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(r.width)][gp_sizeIdxInfo->idxFrom(r.height)][tu.lastPos[id]];
    x[8+2*j]=1+16*q.x/r.width;
    x[9+2*j]=1+16*q.y/r.height;
  }
''')
 put0('ContextModelling.cpp',a)
 p0=src/'DecoderLib/VLCReader.cpp';a=p0.read_text()
 a=replace(a,'  if (pcSPS->m_e10Mode)\n  {','''#ifdef ER_CAPTURE
  CHECK(pcSPS->m_e10Mode,"ER observer requires Current");
  pcSPS->m_e10Mode=27;
#endif
  if (pcSPS->m_e10Mode)
  {''')
 a=a.replace('E10 Light model=%s sampling=%s group=%u identity=0x%04X','ER1 model=%s sampling=%s mode=%u identity=0x%04X')
 put(p0,a)
 p0=src/'DecoderLib/BinDecoder.cpp';a=p0.read_text()
 p1=a.index('  probModel.update(bin);',a.index('TBinDecoder<BinProbModel>::decodeBin('))
 a=a[:p1]+'''#ifdef ER_CAPTURE
  if(e10::target(e10::families[ctxId])){
    extern void erRecord(const e10::State&,unsigned,unsigned,unsigned,const BinProbModel_Std&);
    erRecord(path,ctxId,raw,bin,probModel);
  }
#endif
'''+a[p1:];put(p0,a)
 p0=src/'EncoderLib/VLCWriter.cpp';a=p0.read_text()
 a=replace(a,'          const unsigned id = e10::code(pcSPS->m_e10Mode);','''          const unsigned id = e10::code(pcSPS->m_e10Mode);
          msg(INFO,"ER1 mode=%u identity=0x%04X\\n",pcSPS->m_e10Mode,id);''')
 put(p0,a)
 put0('E10Models.inl','''#if JVET_BJUT_ATG_E10
#ifdef ER_CAPTURE
#include "ERCollect.h"
#else
#include "ERScorer.inl"
#endif
#endif
''')
 put0('ERScorer.inl','''namespace e10 {
 const uint16_t acquisition[48]={};
 unsigned State::additive(unsigned,unsigned,unsigned raw,const BinProbModel_Std&) const{return raw;}
}
''')
if __name__=='__main__':new()
