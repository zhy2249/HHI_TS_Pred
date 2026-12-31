from common import *
def write_src(targ):
 src=targ/'source'
 orig=E/'HHI'
 targ.mkdir(exist_ok=True)
 for f in ['Makefile','CMakeLists.txt','CMakePresets.json','COPYING','.clang-format','.clang-format-ignore']:
  shutil.copyfile(orig/f,targ/f)
 for f in ['cfg','cmake','thirdparty','models','tests']:
  if not(targ/f).exists():shutil.copytree(orig/f,targ/f)
 if not src.exists():shutil.copytree(orig/'source',src,ignore=shutil.ignore_patterns('ERCollect.h','ERLite.inl','ERForest.inl','ERScorer.inl'))
 cm=src/'Lib/CommonLib'
 def old(s):return (orig/'source'/s).read_text()
 def edit(s,t):put(src/s,t)
 f='Lib/CommonLib/TypeDef.h';s=old(f);s=s[:s.index('// ER1.')] + '''// NL1 syntax-family LUT ablations. 0 = retrained Current.
// 100*family + mode. Family 6 merge, 2 skip, 5 levels, 3 CBF.
// Mode 63 = complete; 0..62 = B + input masks; 70 + syntax mask = restricted bins.
#ifndef JVET_BJUT_ATG_NL1
#define JVET_BJUT_ATG_NL1 663
#endif
#if JVET_BJUT_ATG_NL1 && (((JVET_BJUT_ATG_NL1 / 100 != 2) && (JVET_BJUT_ATG_NL1 / 100 != 3) && (JVET_BJUT_ATG_NL1 / 100 != 5) && (JVET_BJUT_ATG_NL1 / 100 != 6)) || ((JVET_BJUT_ATG_NL1 % 100 > 63) && ((JVET_BJUT_ATG_NL1 % 100 < 71) || (JVET_BJUT_ATG_NL1 % 100 > (JVET_BJUT_ATG_NL1 / 100 == 5 ? 84 : 76)))))
#error "Invalid NL1 family or subset"
#endif
#define JVET_BJUT_ATG_E10 (JVET_BJUT_ATG_NL1 ? 3 : 0)
''' +s[s.index('#if JVET_BJUT_ATG_E10 < 0'):]
 edit(f,s)
 f='Lib/CommonLib/CommonDef.h';s=old(f)
 s=s[:s.index('constexpr unsigned limit=47;')]+'''constexpr unsigned limit=676;
constexpr const char *revision="NL1";
constexpr bool allowed(unsigned v) {
  const unsigned t=v/100, m=v%100;
  return (t==2||t==3||t==5||t==6)&&(m<=63||(m>=71&&m<=(t==5?84:76)));
}
constexpr unsigned code(unsigned m){return allowed(m)?0xf000u+(m/100)*256u+(m%100):0u;}
constexpr unsigned fromCode(unsigned id) {
  const unsigned m=((id>>8)&15)*100+(id&255);
  return code(m)==id && allowed(m) ? m : 0u;
}
constexpr int encoderMode(){return JVET_BJUT_ATG_NL1;}
extern const uint16_t acquisition[limit+1];
''' +s[s.index('enum Inputs : unsigned'):];edit(f,s)
 f='Lib/CommonLib/Contexts.h';s=old(f).replace('if (!t || (mode%10!=7 && t!=mode%10)) return raw;', '''if (!t || t!=mode/100) return raw;
    const unsigned partCode=mode%100;
    if(partCode>70) {
      const unsigned bit=t==6?g-3:t==2?c-25:t==3?(c<170?0:c<175?1:2):
        unsigned(std::clamp(int(a.kind)-1,0,3));
      if(!((partCode-70)&(1u<<bit)))return raw;
    }''')
 edit(f,s)
 for f in ['Lib/DecoderLib/VLCReader.cpp','Lib/DecoderLib/BinDecoder.cpp','Lib/EncoderLib/VLCWriter.cpp','App/EncoderApp/encmain.cpp','App/DecoderApp/decmain.cpp']:
  s=re.sub(r'#ifdef ER_CAPTURE\n.*?#endif\n','',old(f),flags=re.S).replace('ER1 ','NL1 ').replace('matching E10 Light group and revision','matching NL1 group and revision')
  edit(f,s)
 f='Lib/CommonLib/E10Models.inl';edit(f,'''#if JVET_BJUT_ATG_E10
#include "ERFields.h"
#include "NL1Data.inl"
namespace e10 {
namespace {
#include "EROdds.h"
inline unsigned nl1Sum(unsigned raw, const uint16_t* x, const NL1Head &h) {
  int d=0;
  for(int i=h.first;i<h.first+h.n;i++){
    const auto &w=nl1Tables[i];
    unsigned addr=0;
    for(unsigned b=0;b<6;b++) addr |= unsigned(x[w.index[b]]<=w.ceiling[b])<<b;
    d+=w.value[addr];
  }
  if(h.precision==0)
    return oddsRow(raw,std::clamp(d*int(h.mul)+194*int(h.div),0,384*int(h.div))/(4*int(h.div)));
  const int unit=64*int(h.div),shift=3*int(h.precision);
  const int a=std::clamp(d*int(h.mul)*int(h.precision)+unit/2+unit*shift,0,2*unit*shift);
  const uint64_t num=uint64_t(nl1Ratio[a/unit])*(2*raw+1);
  return unsigned((num<<9)/(num+1048576ULL*(1023-2*raw)));
}
}
unsigned State::additive(unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m)const {
  const unsigned b=g<6?g:g==9?(c<170?6:7):unsigned(11+std::clamp(int(a.kind)-1,0,2));
  const unsigned origin=mode%100>70?mode/100*100+63:mode;
  const unsigned head0=nl1Index[origin];
  const unsigned idx=head0+b-(g==2?2:g<=5?3:g==9?6:11);
  uint16_t x[ER_DIM];
  gather(*this,int(c),int(raw),m,x);
  return nl1Sum(raw,x,nl1Heads[idx]);
}
}
#endif
''')
 put(cm/'NL1Data.inl','''#error NL1 data missing, generate frozen models before building
''') if not (cm/'NL1Data.inl').exists() else None
if __name__=='__main__':write_src(proj)

