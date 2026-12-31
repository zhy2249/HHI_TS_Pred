from play import *
from collections import defaultdict
origin=X/'HHI';src=proj/'source'
def read0(f):return (origin/'source'/f).read_text()
def mask(ids,shift):return '0x%08Xu'%sum(1<<(i-shift)for i in ids)
def front(q):
 h=int(q['scope'])
 r=[0]*21
 if h==1:r[:4]=[3]*4
 if h>=2:r[:20]=[3]*20
 if h==3:r[20]=3
 if h==4:r[13:17]=[2]*4
 if h==5:r[10:17]=[2]*7
 r[0]=int(q['map'])or 4
 pool=fixed(q['keys'])
 branches=(448 if pool&(ai|ci)or h else 0)|(63 if pool&(bi|ci)or h else 32)
 run=(2 if r[0]==1 else 0)|(4 if int(q['trail'])or 2 in r else 0)|(8 if 3 in r or pool&ci else 0)
 return r,branches,run
def definitions(pl):
 gates=[front(q)for q in pl]
 rows0=',\n'.join('  {'+','.join(map(str,a))+'}'for a,b,c in gates)
 return '''constexpr unsigned limit=%d;
inline constexpr uint16_t ids[limit+1]={0,%s};
// 0 Current, 1 VRM-L, 2 W1, 3 J3-Add, 4 selected SplitFlag tables.
inline constexpr uint8_t familyRoute[limit+1][21]={
  {},
%s
};
inline unsigned code(unsigned m){return m<=limit?ids[m]:0;}
inline unsigned fromCode(unsigned id){for(unsigned i=1;i<=limit;i++) if(ids[i]==id)return i;return 0;}
constexpr unsigned encoderMode(){return JVET_BJUT_SF1_MODE;}
enum Inputs : unsigned {P=1,H=2,S=4,F=8,A=16,K=32,V=64,R=128,M=256};
inline constexpr uint16_t acquisition[limit+1]={0,%s};
inline bool uses(unsigned m,unsigned flags) { return (acquisition[m]&flags)!=0; }
inline constexpr unsigned providers[limit+1]={0,%s};
'''%(len(pl),','.join(q['sps']for q in pl),rows0,','.join(str(b)for a,b,c in gates),','.join(str(c)for a,b,c in gates))
def xcode(pl):
 def fields(source,prefix):
  return '\n'.join('    [[maybe_unused]] '+re.sub(r'\bq([0-9]+)',prefix+r'\1',s.strip())for s in source.splitlines()if re.match(r' +const (?:uint16_t|int) q\d+=',s))
 # Ensure no VRM-L SplitFlag address consumes the transformed positions.
 for i in ai:assert not (set(map(int,re.findall(r't\[(\d+)\]',ad[i]))) & (set(range(44,52))|set(range(57,62))))
 p0='''namespace e10 {
// SF1: all constants, predicates and table entries are inherited from R1.
// A addresses for SplitFlag do not read positions modified by projectScale.
// Therefore an A/C mix needs neither another temporal copy nor another sample.
template<unsigned MA,unsigned MB,unsigned MC,int Z0,int Z1,int ZC>
unsigned State::crossSplit(unsigned c,unsigned raw,const BinProbModel_Std &m) const
{
  int da=0,db=0,dc=-ZC;
  [[maybe_unused]] const auto &p=memory;
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  if constexpr(MA!=0) {
    const auto *t=texture9;
    const unsigned ctx=c;
    if(a.inter) {
'''
 for i in sorted(ai):p0+='      if constexpr(MA & (1u<<%d)) da+=weights[%d][%s];\n'%(i,i,ad[i])
 p0+='''    }
  }
  if constexpr(MB!=0) {
    const Point a=point(*this,c,m,raw);
    constexpr int g=0;
'''+fields(tb,'q')+'\n    db=-Z0;\n'
 for i in sorted(bi):
  if i==36:p0+='    if(!(this->a.qp>0 && this->a.qp<=94)) {\n      db-=Z1;\n'
  p0+=('      ' if i>=36 else'    ')+'if constexpr(MB & (1u<<%d)) db+=part<%d>(%d,%s);\n'%(i-20,int(sc[i]).bit_length()-1,i-20,ad[i])
 p0+='''    }
  }
  if constexpr(MC!=0) {
'''+fields(tc,'q')+'\n    int d0=0,d1=0,d2=0,d3=0;\n'
 for i in sorted(ci):
  p0+='    if constexpr(MC & (1u<<%d)) d%d+=weight<%d>(%d,%s);\n'%(i-52,(i-52)%4,sc[i],i-52,ad[i])
 p0+='''    dc+=(d0+d1)+(d2+d3);
  }
  // A is in ln(2)/16; W1 in 1/64; C in ln(2)/64. One final projection.
  return finish(raw,4*da+floor2(1477*db+512,10)+dc);
}
unsigned State::splitBank(unsigned c,unsigned raw,const BinProbModel_Std&m)const
{
  switch(mode) {
'''
 code=defaultdict(list)
 for q in pl:
  if int(q['map']):continue
  x=fixed(q['keys'])
  args=','.join([mask(x&ai,0),mask(x&bi,20),mask(x&ci,52),*map(str,bias(x))])
  code[args].append(q)
 for args,k in code.items():
  for t in k:p0+=f"  case {t['id']}: // {t['short']}\n"
  p0+='    return crossSplit<'+args+'>(c,raw,m);\n'
 p0+='''  default: return raw;
  }
}
} // namespace e10
'''
 return p0
def generate(pl,selected):
 proj.mkdir(exist_ok=True)
 for f in ['Makefile','CMakeLists.txt','CMakePresets.json','COPYING']:shutil.copyfile(origin/f,proj/f)
 for t in ('source','cfg','cmake','thirdparty','tests','models','scripts'):
  if not(proj/t).exists():shutil.copytree(origin/t,proj/t,ignore=shutil.ignore_patterns('keystore') if t!='scripts' else lambda d,fs:[k for k in fs if not k.endswith(('.cpp','.h','.hpp'))])
 assert all(int(t['id'])==j+1 for j,t in enumerate(pl))
 f='Lib/CommonLib/TypeDef.h';s=read0(f)
 s=s[:s.index('// FD2. Frozen')]+f'''// SF1. Frozen SplitFlag tables. 0 restores the retrained Current.
// The package includes SF1-modes.csv. No training files are needed.
#ifndef JVET_BJUT_SF1_MODE
#define JVET_BJUT_SF1_MODE {selected}
#endif
#if JVET_BJUT_SF1_MODE<0 || JVET_BJUT_SF1_MODE>{len(pl)}
#error Unsupported SF1 mode
#endif
#define JVET_BJUT_ATG_E10 (JVET_BJUT_SF1_MODE ? 3 : 0)
'''+s[s.index('#if JVET_BJUT_ATG_E10 < 0'):]
 put(src/f,s)
 f='Lib/CommonLib/CommonDef.h';s=read0(f);a=s.index('constexpr unsigned limit=210;')
 put(src/f,s[:a]+definitions(pl)+s[s.index('\n}',s.index('inline constexpr unsigned providers',a))+1:])
 f='Lib/CommonLib/Contexts.h';s=read0(f)
 s=replace(s,'  unsigned run(unsigned c,unsigned raw,const BinProbModel_Std &m){','''  template<unsigned MA,unsigned MB,unsigned MC,int Z0,int Z1,int ZC>
  unsigned crossSplit(unsigned c,unsigned raw,const BinProbModel_Std &m)const;
  unsigned splitBank(unsigned c,unsigned raw,const BinProbModel_Std &m)const;
  unsigned run(unsigned c,unsigned raw,const BinProbModel_Std &m){''')
 s=replace(s,'    if(chosen==1) {','    if(chosen==4)return splitBank(c,raw,m);\n    if(chosen==1) {')
 put(src/f,s)
 f='Lib/CommonLib/E10Models.inl';s=read0(f)
 put(src/f,s[:s.rindex('#endif')]+xcode(pl)+'#endif\n')
 for f in ('Lib/EncoderLib/VLCWriter.cpp','Lib/DecoderLib/VLCReader.cpp','App/EncoderApp/encmain.cpp'):
  put(src/f,read0(f).replace('FD2','SF1'))
 write(proj/'SF1-modes.csv',pl)
if __name__=='__main__':generate(plans,17)
