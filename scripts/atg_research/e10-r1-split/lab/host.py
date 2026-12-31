from choices import *
base=E/'G3';src=proj/'source';cm=src/'Lib/CommonLib'
def original(s):return (base/'source'/s).read_text()
def install():
 proj.mkdir(exist_ok=True)
 for f in ['Makefile','CMakeLists.txt','CMakePresets.json','COPYING']:
  if not (proj/f).exists():shutil.copyfile(base/f,proj/f)
 for f in ['source','cfg','thirdparty','cmake','tests','models','scripts']:
  if not(proj/f).exists():shutil.copytree(base/f,proj/f)
 a=get('base_models')+get('cross_models')
 assert all(int(v['mode'])==i for i,v in enumerate(a,1))and len(a)==210
 assert len({v['sps']for v in a})==len(a)
 f='Lib/CommonLib/TypeDef.h';s=original(f);s=s[:s.index('// ER1 fixed-design')]+'''// FD2. Frozen BVI-DVC R1 LUTs. 0 restores the retrained Current.
// 1..24 preserve ER1 identities. See FD2-modes.csv for frozen routes.
#ifndef JVET_BJUT_FD2_MODE
#define JVET_BJUT_FD2_MODE 201
#endif
#if JVET_BJUT_FD2_MODE<0 || JVET_BJUT_FD2_MODE>210
#error Unsupported FD2 mode
#endif
#define JVET_BJUT_ATG_E10 (JVET_BJUT_FD2_MODE ? 3 : 0)
'''+s[s.index('#if JVET_BJUT_ATG_E10 < 0'):]
 put(src/f,s)
 f='Lib/CommonLib/CommonDef.h';s=original(f)
 route='''constexpr unsigned limit=210;
inline constexpr uint16_t ids[limit+1]={0,'''+','.join(q['sps']for q in a)+'''};
inline constexpr uint8_t familyRoute[limit+1][21]={
 {},
'''+',\n'.join(' {'+','.join(q['route'])+'}'for q in a)+'''
};
inline unsigned code(unsigned m){return m<=limit?ids[m]:0;}
inline unsigned fromCode(unsigned id){for(unsigned i=1;i<=limit;i++) if(ids[i]==id)return i;return 0;}
constexpr unsigned encoderMode(){return JVET_BJUT_FD2_MODE;}
enum Inputs : unsigned {P=1,H=2,S=4,F=8,A=16,K=32,V=64,R=128,M=256};
inline constexpr uint16_t acquisition[limit+1]={0,'''+','.join(str((448 if '1' in z['route']or'3'in z['route']else 0)|(63 if '2'in z['route']or'3'in z['route']else 32))for z in a)+'''};
inline bool uses(unsigned m,unsigned flags) { return (acquisition[m]&flags)!=0; }
inline constexpr unsigned providers[limit+1]={0,'''+','.join(str(sum(1<<int(g)for g in set(z['route'])if g!='0'))for z in a)+'''};
'''
 s=s[:s.index('constexpr unsigned profile = JVET_BJUT_ATG_E10;')]+route+s[s.index('\n}',s.index('inline bool uses(unsigned m,unsigned flags)'))+1:]
 put(src/f,s)
 f='Lib/CommonLib/Contexts.h'
 lines=original(f).splitlines(keepends=True)
 def part(l,r):return ''.join(lines[l-1:r])
 assert 'struct State'in part(1323,1323)
 # The common State has the union of the original observed fields, with a single truth history.
 pre=part(1,1083) if False else original(f).split('#if JVET_BJUT_ATG_E10 == 1\nnamespace e10 {')[0]
 assert pre.endswith('}\n\n')
 body=part(1125,1180)+part(1270,1322)
 body+='namespace fd2 {\n'+(lab/'units.h').read_text().replace('#pragma once','')+'\n}\n'
 body+=part(1323,1338)+part(1210,1224)+'''  Trail trail{};
  uint16_t temporalInput[144]{};
  unsigned temporal(unsigned group,unsigned ctx,unsigned raw)const;
  unsigned limited(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
'''+part(1248,1258)+'''  unsigned run(unsigned c,unsigned raw,const BinProbModel_Std &m){
    slot=-1;
    const unsigned g=families[c];
    const unsigned item=fd2::partid(c,unsigned(std::clamp(int(a.kind)-1,0,3)));
    const unsigned chosen=familyRoute[mode][item];
    if(chosen==1) {
      if(!a.inter || g==12 || g==14 || g==16 || g==18)return raw;
      return temporal(g,c,raw);
    }
    if(chosen==2) {
      if(a.qp>0&&a.qp<=94)return g==12?raw:limited(c,raw,m);
      return request(c,raw,m);
    }
    return chosen==3 && g!=12?additive(g,c,raw,m):raw;
  }
  void advance(unsigned c,unsigned r,unsigned row,unsigned y) {
    if(slot>=0)adjust[slot].observe(feature,row,y);
    if(providers[mode]&4u)trail.see(c,r,y,memory.tick);
    memory.observe(c,r,y);
  }
};
} // namespace e10
#endif
#endif
'''
 put(src/f,pre+body)
 f='Lib/CommonLib/E10Models.inl';lines=original(f).splitlines(keepends=True)
 assert len(lines)==6026 and 'unsigned State::temporal' in lines[517]
 s='#pragma once\n#if JVET_BJUT_ATG_E10\n// Fixed ER1-R1 tables. No learned parameters are updated by FD2.\n'+part(13,45)+part(49,712)+part(714,3549)+part(3551,6025)+'\n#endif\n'
 s,n=re.subn(r'#if JVET_BJUT_ER_REFERENCE == 2\n(.*?)#elif JVET_BJUT_ER_REFERENCE == 1\n.*?#endif\n',r'\1',s,flags=re.S)
 assert n==4 and 'ER_REFERENCE'not in s
 s=s.replace('const auto *t = texture9;', 'const auto *t = temporalInput;')
 put(src/f,s)
 f='Lib/CommonLib/ContextModelling.cpp';s=original(f)
 s=replace(s,'  if (uses(s.mode,V|M))projectScale(t);','''  if(providers[s.mode]&2u)std::copy_n(t,144,s.temporalInput);
  if((providers[s.mode]&8u)&&uses(s.mode,V|M))projectScale(t);''')
 put(src/f,s)
 for f in ['Lib/EncoderLib/CABACWriter.cpp','Lib/DecoderLib/CABACReader.cpp']:
  s=original(f)
  s=replace(s,'std::fill_n(p.texture9, 144, uint16_t(0));','std::fill_n(p.texture9, 144, uint16_t(0));\n    std::fill_n(p.temporalInput,144,uint16_t(0));')
  put(src/f,s)
 f='Lib/DecoderLib/VLCReader.cpp';s=original(f)
 s=s.replace('ER1 control model=%s sampling=%s mode=%u identity=0x%04X','FD2 R1 model=%s sampling=%s mode=%u identity=0x%04X').replace('e10::stageName()','"frozen"').replace('e10::profile == 2','!e10::uses(pcSPS->m_e10Mode,e10::V|e10::R|e10::M)').replace('matching E10 Light group and revision','matching FD2 route')
 put(src/f,s)
 f='Lib/EncoderLib/VLCWriter.cpp';put(src/f,original(f).replace('ER1 control encoder','FD2 R1 encoder'))
 f='App/EncoderApp/encmain.cpp';s=original(f).replace('E10 Light group=%u model=%s','FD2 mode=%u model=%s').replace('e10::profile, e10::stageName()','e10::encoderMode(), "BVI-R1"');put(src/f,s)
 write(proj/'FD2-modes.csv',a)
if __name__=='__main__':install()

