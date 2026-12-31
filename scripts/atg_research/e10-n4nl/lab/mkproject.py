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
 f='Lib/CommonLib/TypeDef.h';s=old(f);s=s[:s.index('// ER1.')] + '''// NL4 syntax-family LUT ablations. 0 = retrained Current.
// 100*family + mode. Family 4 last position. No new temporal inputs.
// Mode 63 = complete; 0..62 = B + input masks; 70 + syntax mask = restricted bins.
#ifndef JVET_BJUT_ATG_NL4
#define JVET_BJUT_ATG_NL4 463
#endif
#if JVET_BJUT_ATG_NL4 && ((JVET_BJUT_ATG_NL4/100!=4) || (JVET_BJUT_ATG_NL4%100>63 && (JVET_BJUT_ATG_NL4%100<71 || JVET_BJUT_ATG_NL4%100>76)))
#error "Invalid NL4 family or subset"
#endif
#define JVET_BJUT_ATG_E10 (JVET_BJUT_ATG_NL4 ? 3 : 0)
''' +s[s.index('#if JVET_BJUT_ATG_E10 < 0'):]
 edit(f,s)
 f='Lib/CommonLib/CommonDef.h';s=old(f)
 s=s[:s.index('constexpr unsigned limit=47;')]+'''constexpr unsigned limit=676;
constexpr const char *revision="NL4";
constexpr bool allowed(unsigned v) {
  const unsigned t=v/100, m=v%100;
  return (t==4)&&(m<=63||(m>=71&&m<=76));
}
constexpr unsigned code(unsigned m){return allowed(m)?0xf000u+(m/100)*256u+(m%100):0u;}
constexpr unsigned fromCode(unsigned id) {
  const unsigned m=((id>>8)&15)*100+(id&255);
  return code(m)==id && allowed(m) ? m : 0u;
}
constexpr int encoderMode(){return JVET_BJUT_ATG_NL4;}
extern const uint16_t acquisition[limit+1];
''' +s[s.index('enum Inputs : unsigned'):];edit(f,s)
 f='Lib/CommonLib/Contexts.h';s=old(f).replace('if (!t || (mode%10!=7 && t!=mode%10)) return raw;', '''if (!t || t!=mode/100) return raw;
    const unsigned partCode=mode%100;
    if(partCode>70) {
      const unsigned bit=(c<750||(c>=1125&&c<1164))?0:(c<789||c>=1164)?1:2;
      if(!((partCode-70)&(1u<<bit)))return raw;
    }''')
 edit(f,s)
 for f in ['Lib/DecoderLib/VLCReader.cpp','Lib/DecoderLib/BinDecoder.cpp','Lib/EncoderLib/VLCWriter.cpp','App/EncoderApp/encmain.cpp','App/DecoderApp/decmain.cpp']:
  s=re.sub(r'#ifdef ER_CAPTURE\n.*?#endif\n','',old(f),flags=re.S).replace('ER1 ','NL4 ').replace('matching E10 Light group and revision','matching NL4 group and revision')
  edit(f,s)
 f='Lib/CommonLib/E10Models.inl';edit(f,'''#if JVET_BJUT_ATG_E10
#include "ERFields.h"
#include "NL4Data.inl"
namespace e10 {
namespace {
#include "EROdds.h"
inline unsigned nl4Sum(unsigned raw, const uint16_t* x, const NL4Head &h) {
  int d=0;
  for(int i=h.first;i<h.first+h.n;i++){
    const auto &w=nl4Tables[i];
    unsigned addr=0;
    for(unsigned b=0;b<6;b++) addr |= unsigned(x[w.index[b]]<=w.ceiling[b])<<b;
    d+=w.value[addr];
  }
  if(h.precision==0)
    return oddsRow(raw,std::clamp(d*int(h.mul)+194*int(h.div),0,384*int(h.div))/(4*int(h.div)));
  const int unit=64*int(h.div),shift=3*int(h.precision);
  const int a=std::clamp(d*int(h.mul)*int(h.precision)+unit/2+unit*shift,0,2*unit*shift);
  const uint64_t num=uint64_t(nl4Ratio[a/unit])*(2*raw+1);
  return unsigned((num<<9)/(num+1048576ULL*(1023-2*raw)));
}
}
unsigned State::additive(unsigned,unsigned c,unsigned raw,const BinProbModel_Std&m)const {
  const unsigned b=(c<750||(c>=1125&&c<1164))?0:(c<789||c>=1164)?1:2;
  const unsigned origin=mode%100>70?mode/100*100+63:mode;
  const unsigned head0=nl4Index[origin];
  const unsigned idx=head0+b;
  uint16_t x[ER_DIM];
  gather(*this,int(c),int(raw),m,x);
  return nl4Sum(raw,x,nl4Heads[idx]);
}
}
#endif
''')
 put(cm/'NL4Data.inl','''#error NL4 data missing, generate frozen models before building
''') if not (cm/'NL4Data.inl').exists() else None
if __name__=='__main__':write_src(proj)

