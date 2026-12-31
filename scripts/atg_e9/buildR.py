"""Compact serial reference R0. Rebuild from an explicit CP3 source manifest."""
from foundation import *
import math
c=w/'source/Lib/CommonLib'
def install():
    old=m.parents[1]
    def edit(name,changes):
        src=old/'source'/name;dest=w/'source'/name
        text=src.read_text()
        for before,after in changes:
            assert text.count(before)==1,(name,before)
            text=text.replace(before,after)
        assert dest.read_text() in [src.read_text(),text],dest
        dest.write_text(text)
    config='''
#ifndef JVET_BJUT_ATG_E9
#if JVET_BJUT_ATG_E85
#define JVET_BJUT_ATG_E9 1
#else
#define JVET_BJUT_ATG_E9 0
#endif
#endif
#if JVET_BJUT_ATG_E9 < 0 || JVET_BJUT_ATG_E9 > 1 || (JVET_BJUT_ATG_E9 && !JVET_BJUT_ATG_E85)
#error "E9 needs a supported profile and an enabled E8.5 pipeline"
#endif
namespace Atg9 {
inline constexpr unsigned profiles=1;
inline constexpr unsigned first=12;
inline constexpr unsigned marker=0xe911;
inline constexpr unsigned limit=JVET_BJUT_ATG_E9 ? first+profiles-1 : (JVET_BJUT_ATG_E85 ? 6u+Atg85::profiles : JVET_BJUT_ATG_E83 ? 6u : 4u);
inline constexpr char revision[]="R0";
constexpr unsigned mark(unsigned m){return JVET_BJUT_ATG_E9 && m>=first && m<=limit ? marker+m-first : 0;}
constexpr unsigned fromMark(unsigned v){return JVET_BJUT_ATG_E9 && v>=marker && v<marker+profiles ? first+v-marker : 0;}
}
'''
    idx='  return JVET_BJUT_ATG_E85 && m>marker && m<=marker+profiles ? 6+(m-marker) : 0;'+chr(10)+'}'+chr(10)+'}'
    edit('Lib/CommonLib/Atg85Config.h',[(idx,idx+config)])
    edit('Lib/CommonLib/AtgPathConfig.h',[
      ('  if (lite &&',r'''  const char *e9 = std::getenv("HHI_ATG_E9");
  if (e9 && (*e9 < '0' || *e9 > '0'+Atg9::profiles || e9[1] || s || newMode || lite)) return -1;
  const int profile = e9 ? *e9-'0' : (s || newMode || lite ? 0 : JVET_BJUT_ATG_E9);
  if (profile) return JVET_BJUT_ATG_E9 ? int(Atg9::first)+profile-1 : -1;
  if (e9) return 0;
  if (lite &&'''),
      ('return Atg85::mark(m) ?', 'return Atg9::mark(m) ? Atg9::mark(m) : Atg85::mark(m) ?'),
      ('return Atg85::fromMark(w) ?', 'return Atg9::fromMark(w) ? Atg9::fromMark(w) : Atg85::fromMark(w) ?')])
    for side in ['Encoder','Decoder']:
        edit('Lib/'+side+'Lib/Bin'+side+'.h',[('(JVET_BJUT_ATG_E85 ? 6u+Atg85::profiles : JVET_BJUT_ATG_E83 ? 6u : 4u)','Atg9::limit')])
    edit('Lib/CommonLib/AtgPath.h',[('  Response response[20]{};', '  Response response[20]{};\n  uint16_t texture9[25]{};')])
    edit('Lib/CommonLib/Atg85.h',[
        ('#include "Atg83Direct.h"', '#include "Atg83Direct.h"\n#if JVET_BJUT_ATG_E9\n#include "Atg9Predict.h"\n#endif'),
        ('  p.lastRow=r;\n  if (p.mode>=10', '  [[maybe_unused]] const unsigned previous=p.lastRow;\n  p.lastRow=r;\n  if (p.mode>=10'),
        ('p.mode==11 ? adjustedProposal','p.mode>=11 ? adjustedProposal'),
        ('    return p.response[g].predict(r,z);', '''    const unsigned q=p.response[g].predict(r,z);
#if JVET_BJUT_ATG_E9
    if (p.mode>=Atg9::first) return Atg9::project(p,c,g,r,q,previous,model);
#endif
    return q;'''),
        ('  return v;\n}\ninline void finish(','''#if JVET_BJUT_ATG_E9
  if (p.mode>=Atg9::first) return Atg9::project(p,c,g,r,v,previous,model);
#endif
  return v;
}
inline void finish(''')])
    for side,file in [('Encoder','Writer'),('Decoder','Reader')]:
        line='Atg83::open(path83.evidence,cuRestrictedLeft[ch],cuRestrictedAbove[ch],cs,partitioner);'
        edit(f'Lib/{side}Lib/CABAC{file}.cpp',[
          ('#include "CommonLib/Atg83Observe.h"','#include "CommonLib/Atg83Observe.h"\n#include "CommonLib/Atg9Observe.h"'),
          (line,line+'''
#if JVET_BJUT_ATG_E9
    if (path83.mode>=Atg9::first) Atg9::sample(cs,partitioner,path83.texture9);
#endif''')])
    edit('App/EncoderApp/encmain.cpp',[
       ('  const int pathMode = AtgPath::encoderMode();',r'''  const int pathMode = AtgPath::encoderMode();
  fprintf(stdout,"ATG E9 encoder compiled=%d revision=%s mode=%d\n",int(JVET_BJUT_ATG_E9),Atg9::revision,pathMode);'''),
       ('pathMode >= 7 ? pathMode-6', 'pathMode >= 7 && pathMode < 12 ? pathMode-6'),
       ('HHI_ATG_E83/HHI_ATG_E85 mode.', 'HHI_ATG_E83/HHI_ATG_E85/HHI_ATG_E9 mode.')])
    edit('App/DecoderApp/decmain.cpp',[('  fprintf(stdout, "ATG E8.5 decoder',r'''  fprintf(stdout,"ATG E9 decoder compiled=%d revision=%s source=SPS\n",int(JVET_BJUT_ATG_E9),Atg9::revision);
  fprintf(stdout, "ATG E8.5 decoder''')])
    edit('Lib/DecoderLib/VLCReader.cpp',[
       ('pcSPS->m_atgPathMode >= 7 ? pcSPS->m_atgPathMode-6','pcSPS->m_atgPathMode >= 7 && pcSPS->m_atgPathMode < 12 ? pcSPS->m_atgPathMode-6'),
       ('  msg(INFO, "ATG E8.5 SPS profile=',r'''  msg(INFO, "ATG E9 SPS profile=%u\n", pcSPS->m_atgPathMode>=12 ? pcSPS->m_atgPathMode-11 : 0);
  msg(INFO, "ATG E8.5 SPS profile=''')])
    s=(t/'land.hpp').read_text()
    x=s[s.index('inline void ref'):s.index('inline void mode')].replace('inline void ref','inline void sample')
    x=x.replace('  auto &sl=', '  std::fill_n(t,25,uint16_t(0));\n  auto &sl=')
    x=x.replace('unsigned grad[4]{},step[4]{},splits[4]{}','unsigned grad[4]{},step[4]{}')
    x=x[:x.index('    if((i&1)')]+x[x.index('  }\n  t[0]'):]
    x=x.replace('j<3;j++','j<2;j++').replace('j==0?grad:j==1?step:splits','j==0?grad:step').replace('  t[31]=1;','')
    (c/'Atg9Observe.h').write_text('#pragma once\n#include "Atg85Config.h"\n#if JVET_BJUT_ATG_E9\n#include "Picture.h"\n#include "Atg83Observe.h"\nnamespace Atg9 {\n'+x+'}\n#endif\n')
if __name__=='__main__':install()
