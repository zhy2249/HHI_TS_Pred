from env5 import *
verifym1()
def define(s):
 return s[:s.index('// E10-M1.')]+'''// N1-V5. Self-contained two-bank split predictor. 0 = retrained Current.
#ifndef JVET_BJUT_ATG_N1
#define JVET_BJUT_ATG_N1 1
#endif
#if (JVET_BJUT_ATG_N1 != 0 && JVET_BJUT_ATG_N1 != 1) || !CABAC_RETRAINED_INIT
#error "Choose 0 or 1 and retrained CABAC"
#endif
#define JVET_BJUT_ATG_E10 (3 * JVET_BJUT_ATG_N1)
'''+s[s.index('#ifndef __COMMONDEF__'):]
def common(s):
 return s[:s.index('constexpr const char *revision = profile')]+'''extern const unsigned n1Identity;
extern const char *const revision;
inline unsigned code(unsigned m) { return m == profile ? n1Identity : 0; }
inline unsigned fromCode(unsigned id) { return id == n1Identity ? profile : 0; }
constexpr int encoderMode() { return int(profile); }
'''+s[s.index('enum Inputs : unsigned'):]
patch('Lib/CommonLib/TypeDef.h',define)
patch('Lib/CommonLib/CommonDef.h',common)
patch('Lib/CommonLib/Contexts.h',lambda s:replace(s,'''    const unsigned g = families[c];
    if (g == 12) return raw;
    return additive(g, c, raw, m);''','''    if (c >= 25) return raw;
    return additive(unsigned(c >= 10), c, raw, m);'''))
patch('Lib/DecoderLib/VLCReader.cpp',lambda s:s.replace('E10 model mismatch: use matching E10 Light group and revision','N1-V5 model identity mismatch').replace('E10 Light model=','N1-V5 model='))
patch('App/EncoderApp/encmain.cpp',lambda s:s.replace('E10 Light group=','N1-V5 group='))
f=cm/'E10Models.inl';t=(oldcm/f.name).read_text()
put(f,t[:t.index('#if JVET_BJUT_ATG_E10 == 1\n')]+'''namespace e10 {
const unsigned n1Identity=0x9cff;
const char* const revision="N1-V5-collect";
unsigned State::additive(unsigned,unsigned,unsigned raw,const BinProbModel_Std&)const{return raw;}
}
''')
put(lab/'prefix.inc',t[t.index('#if JVET_BJUT_ATG_E10 == 1 ||'):t.index('#if JVET_BJUT_ATG_E10 == 1\n')])

