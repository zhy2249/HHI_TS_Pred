from emit import *
src0=stock/'source';src1=proj/'source'
def f0(s):return src0/'Lib/CommonLib'/s
def update(cm):
 x=cm.read_text()
 return x
def get(a):return (src0/a).read_text()
def save(a,t):put(src1/a,t.replace('JVET_BJUT_ATG_E10','ST1_SCHEMA'))
def patch(st,lo,hi,rep):
 a=st.index(lo);b=st.index(hi,a)
 return st[:a]+rep+st[b:]
def main():
 assert sha(p/'e10-mixed/source.zip')=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
 sourcezip=zipfile.ZipFile(p/'e10-mixed/source.zip')
 for file in sourcezip.namelist():
  if file.endswith('/')or file.endswith('E10Models.inl'):continue
  rel=file[7:];payload=sourcezip.read(file);target=src1/rel
  if b'JVET_BJUT_ATG_E10'in payload:payload=payload.replace(b'JVET_BJUT_ATG_E10',b'ST1_SCHEMA')
  if not target.exists()or target.read_bytes()!=payload:
   target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)
 common='Lib/CommonLib/'
 a=common+'TypeDef.h'
 x=patch(get(a),'// E10-M1.', '#ifndef __COMMONDEF__','''// ST1 single-source tools. Rebuild the encoder and decoder together.
// 0 Current, 1 H, 2 S, 3 F, 4 V, 5 R, 6 M, 7 X, 8 P, 9 A, 10 K, 11 G, 12 C0.
// Scope -1: whole method. 20: split families 0/1. Other tested scopes: one family.
// Only frozen pairs in ST1Scoring.inl are valid. No runtime model selection.
#ifndef JVET_BJUT_ATG_E10_ST1
#define JVET_BJUT_ATG_E10_ST1 1
#endif
#ifndef JVET_BJUT_ATG_E10_ST1_SCOPE
#define JVET_BJUT_ATG_E10_ST1_SCOPE -1
#endif
#define JVET_BJUT_ATG_E10 0
#if JVET_BJUT_ATG_E10_ST1 < 0 || JVET_BJUT_ATG_E10_ST1 > 12 || (JVET_BJUT_ATG_E10_ST1 && !CABAC_RETRAINED_INIT) || (!JVET_BJUT_ATG_E10_ST1 && JVET_BJUT_ATG_E10_ST1_SCOPE != -1) || JVET_BJUT_ATG_E10
#error "Invalid ST1 selection"
#endif
#define ST1_SCHEMA (JVET_BJUT_ATG_E10_ST1 ? 3 : 0)

''')
 put(src1/a,x)
 a=common+'CommonDef.h';x=get(a)
 x=patch(x,'constexpr unsigned profile = JVET_BJUT_ATG_E10;', '}\n#endif\n#endif   // end of #ifndef  __COMMONDEF__','''// Active builds share the same ABI. These values and the scoring function are defined once.
extern const unsigned profile, identity;
extern const char revision[];
inline unsigned code(unsigned m) { return m == profile ? identity : 0; }
inline unsigned fromCode(unsigned id) { return id == identity ? profile : 0; }
inline int encoderMode() { return int(profile); }
constexpr unsigned limit = 12;
enum Inputs : unsigned { R=1, K=2 };
inline bool uses(unsigned m, unsigned flags) { return (m==5 && (flags&R)) || (m==10 && (flags&K)); }
''');save(a,x)
 a=common+'Contexts.h';x=get(a)
 first=x.index('#if JVET_BJUT_ATG_E10 == 1\nnamespace e10 {')
 second=x.index('#else\nnamespace e10 {\ninline unsigned bits(unsigned x){',first)
 x=x[:first]+x[second+6:]
 x=x.replace('  unsigned additive(unsigned g, unsigned c, unsigned raw, const BinProbModel_Std &m) const;', '''  int16_t bias[6]{}, errors[6]{};
  uint8_t age[6]{};
  int8_t calSlot=-1;''')
 x=patch(x,'  unsigned run(unsigned c, unsigned raw, const BinProbModel_Std &m) const','};\n} // namespace e10\n#endif\n#endif\n#endif','''  unsigned run(unsigned c, unsigned raw, const BinProbModel_Std &m);
  void advance(unsigned c, unsigned raw, unsigned row, unsigned y) {
    if (mode == 1) memory.observe(c,raw,y);
    else if (!seenNode) memory.tick = 1;
    if (mode == 12 && calSlot >= 0) {
      const int k=calSlot;
      if (age[k] == 15) {
        const int v=int(errors[k])-int(bias[k])+128;
        bias[k]+=v>=0?v>>8:-((-v+255)>>8);
        age[k]=0;errors[k]=0;
      } else {
        errors[k]+=1024*int(y)-2*int(row)-1;
        ++age[k];
      }
    }
  }
''')
 x=replace(x,'};\n} // namespace e10\n#endif\n#endif\n#endif','};\n} // namespace e10\n#endif\n#endif');save(a,x)
 a=common+'Contexts.cpp';save(a,replace(get(a),'#include "E10Models.inl"','#include "ST1Scoring.inl"'))
 a='App/EncoderApp/encmain.cpp';save(a,replace(get(a),'  fprintf(stdout, "E10 Light group=%u model=%s\\n", e10::profile, e10::revision);','  fprintf(stdout, "EXPERIMENT: %s identity=0x%04X\\n",e10::revision,e10::identity);'))
 a='Lib/DecoderLib/VLCReader.cpp';x=get(a)
 x=patch(x,'    msg(INFO, "E10 Light model=', '  }\n#endif\n}', '''    msg(INFO,"EXPERIMENT: %s identity=0x%04X\\n",e10::revision,e10::code(pcSPS->m_e10Mode));
''')
 save(a,x.replace('E10 model mismatch: use matching E10 Light group and revision','ST1 identity mismatch').replace('requires E10 support','requires ST1 support'))
 for a in ['Lib/EncoderLib/CABACWriter.cpp','Lib/DecoderLib/CABACReader.cpp']:
  x=get(a).replace('p.evidence.prediction=e10::typeOf(cu);','if(p.mode==8) p.evidence.prediction=e10::typeOf(cu);')
  save(a,x)
 make()
if __name__=='__main__':main()
