from play import *
src=proj/'source'
def read0(n):return (origin/'source'/n).read_text()
def initial():
 proj.mkdir(exist_ok=True)
 for file in ('Makefile','CMakeLists.txt','CMakePresets.json','COPYING'):
  if not (proj/file).is_file():shutil.copyfile(origin/file,proj/file)
 for dr in ('source','cfg','cmake','thirdparty','scripts','tests','models'):
  if not(proj/dr).is_dir():shutil.copytree(origin/dr,proj/dr,ignore=shutil.ignore_patterns('keystore')if dr!='scripts'else lambda d,fs:[k for k in fs if not k.endswith(('.cpp','.h','.hpp'))])
def mask0(m,z):return '0x%08Xu'%sum(1<<(j-z)for j in m)
def codegen(used):
 code='''namespace e10 {
// Frozen R1 equations. Each event selects one compiled set before the single probability projection.
// No VRM-L predicate for N1 uses any of the temporal fields altered by projectScale.
'''
 def fields(s):return '\n'.join('    [[maybe_unused]] '+z.strip() for z in s.splitlines()if re.match(r' +const (uint16_t|int) q\d+=',z))
 for g in [0,1]:
  a,b,c=banks0[g]
  assert all(not(set(map(int,re.findall(r't\[(\d+)\]',address[j])))&(set(range(44,52))|set(range(57,62))))for j in a)
  code+=f'''template<unsigned MA,unsigned MB,unsigned MC,int Z0,int Z1,int ZC>
unsigned State::nj{g}(unsigned c,unsigned raw,const BinProbModel_Std&m) const
{{
  int da=0,db=0,dc=-ZC;
  [[maybe_unused]] const auto&p=memory;
  [[maybe_unused]] const int r=raw,w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  if constexpr(MA!=0) {{
    const auto*t=texture9;
    [[maybe_unused]] const unsigned ctx=c;
    if(a.inter) {{
'''
  for i in sorted(a):code+=f'      if constexpr(MA & (1u<<{i-min(a)})) da+=weights[{i}][{address[i]}];\n'
  code+='''    }
  }
  if constexpr(MB!=0) {
    const Point a=point(*this,c,m,raw);
    [[maybe_unused]] constexpr int g='''+str(g)+';\n'+fields(extract('request',g))+'\n    db=-Z0;\n'
  halfway=min(b)+len(b)//2
  for j in sorted(b):
   if j==halfway:code+='    if(!(this->a.qp>0 && this->a.qp<=94)) {\n      db-=Z1;\n'
   code+=('      'if j>=halfway else'    ')+f'if constexpr(MB & (1u<<{j-min(b)})) db+=part<{int(units[j]).bit_length()-1}>({j-40},{address[j]});\n'
  code+='    }\n  }\n  if constexpr(MC!=0) {\n'+fields(extract('additive',g))+'\n    int d0=0,d1=0,d2=0,d3=0;\n'
  for j in sorted(c):
   k=j-min(c);code+=f'    if constexpr(MC & (1u<<{k})) d{k%4}+=weight<{units[j]}>({j-88},{address[j]});\n'
  code+='''    dc+=(d0+d1)+(d2+d3);
  }
  return finish(raw,dc+4*da+floor2(1477*db+512,10));
}
'''
 code+='''unsigned State::njSelected(unsigned id,unsigned c,unsigned raw,const BinProbModel_Std&m)const
{
  switch(id) {
'''
 for q in used:
  if int(q['kind'])in (0,2):continue
  g=int(int(q['task'])>0);m=parse(q['keys'])
  ids=[mask0(m&s,min(s))for s in banks0[g]]
  args=','.join(ids+[q[x] for x in ['bias0','bias1','biasC']])
  code+=f"  case {int(q['index'])+2}: return nj{g}<{args}>(c,raw,m);\n"
 return code+'''  default: return raw;
  }
}
} // namespace e10
'''
def descriptor(deck,used):
 byid={int(q['index']):q for q in used};meta0=[]
 for q in deck:
  kernels=[byid[int(n)]for n in q['units'].split()]
  ids0=[(0 if h['kind']=='0'else 1 if h['kind']=='2'else 2+int(h['index']))for h in kernels]
  scope0=int(q['scope'])
  flags=511 if scope0 else ((448 if int(q['A'])or int(q['C'])else 0)|(31 if int(q['B'])or int(q['C'])else 0))
  needtrail=int(q['trail'])
  meta0.append('  {{'+','.join(map(str,ids0))+'},'+','.join(map(str,(scope0,flags,needtrail)))+'}')
 out='''constexpr unsigned limit=@N@;
inline constexpr uint16_t ids[limit+1]={0,@SIG@};
struct NJPlan {uint16_t route[4];unsigned span,flags,trail;};
inline constexpr NJPlan njPlan[limit+1]={
  {},
@PLAN@
};
inline unsigned code(unsigned m){return m<=limit?ids[m]:0;}
inline unsigned fromCode(unsigned id){for(unsigned i=1;i<=limit;++i)if(ids[i]==id)return i;return 0;}
constexpr unsigned encoderMode(){return JVET_BJUT_NJ1_MODE;}
enum Inputs : unsigned {P=1,H=2,S=4,F=8,A=16,K=32,V=64,R=128,M=256};
inline bool uses(unsigned m,unsigned flags){return (njPlan[m].flags & flags)!=0;}
'''
 return out.replace('@N@',str(len(deck))).replace('@SIG@',','.join(k['sps']for k in deck)).replace('@PLAN@',',\n'.join(meta0))
def produce(deck,used,dflt):
 initial()
 assert all(int(q['id'])==i for i,q in enumerate(deck,1))
 f='Lib/CommonLib/TypeDef.h';s=read0(f)
 s=s[:s.index('// FD2. Frozen')]+f'''// NJ1. Select one N1 experiment with NJ1-modes.csv. Zero restores retrained Current.
#ifndef JVET_BJUT_NJ1_MODE
#define JVET_BJUT_NJ1_MODE {dflt}
#endif
#if JVET_BJUT_NJ1_MODE<0 || JVET_BJUT_NJ1_MODE>{len(deck)}
#error Invalid NJ1 mode
#endif
#define JVET_BJUT_ATG_E10 (JVET_BJUT_NJ1_MODE ? 3 : 0)
'''+s[s.index('#if JVET_BJUT_ATG_E10 < 0'):]
 put(src/f,s)
 f='Lib/CommonLib/CommonDef.h';s=read0(f);a=s.index('constexpr unsigned limit=210;')
 put(src/f,s[:a]+descriptor(deck,used)+s[s.index('\n}',s.index('inline constexpr unsigned providers',a))+1:])
 f='Lib/CommonLib/Contexts.h';s=read0(f)
 s=s[:s.index('  unsigned run(unsigned c,unsigned raw,const BinProbModel_Std &m){')]+'''  template<unsigned MA,unsigned MB,unsigned MC,int Z0,int Z1,int ZC>
  unsigned nj0(unsigned c,unsigned raw,const BinProbModel_Std&m)const;
  template<unsigned MA,unsigned MB,unsigned MC,int Z0,int Z1,int ZC>
  unsigned nj1(unsigned c,unsigned raw,const BinProbModel_Std&m)const;
  unsigned njSelected(unsigned id,unsigned c,unsigned raw,const BinProbModel_Std&m)const;
  unsigned run(unsigned c,unsigned raw,const BinProbModel_Std &m){
    slot=-1;
    const auto &cfg=njPlan[mode];
    if (c<25) {
      const unsigned u=c<10?0:c<16?1:c<21?2:3;
      const unsigned k=cfg.route[u];
      if(k==0)return raw;
      if(k==1)return (a.qp>0 && a.qp<=94)?limited(c,raw,m):request(c,raw,m);
      return njSelected(k,c,raw,m);
    }
    if(!cfg.span || (cfg.span==1 && fd2::partid(c,0)==20))return raw;
    const unsigned g=families[c];
    return g==12?raw:additive(g,c,raw,m);
  }
'''+s[s.index('  void advance(unsigned c,unsigned r,unsigned row,unsigned y) {'):]
 s=replace(s,'if(providers[mode]&4u)','if(njPlan[mode].trail)')
 put(src/f,s)
 f='Lib/CommonLib/ContextModelling.cpp';s=read0(f)
 s=replace(s,'  if(providers[s.mode]&2u)std::copy_n(t,144,s.temporalInput);\n  if((providers[s.mode]&8u)&&uses(s.mode,V|M))projectScale(t);','  if(uses(s.mode,V|M))projectScale(t);')
 s=replace(s,'  if (uses(s.mode,S|F|P))readNeighbours(s.evidence,left,above,cs,part);','''  // Only an eligible node with a binary choice can emit a split syntax bin.
  const auto& cfg=njPlan[s.mode];
  if (!cfg.span) {
    if (cfg.route[0] && !cfg.route[1] && !cfg.route[2] && !cfg.route[3] &&
        !(canSpl[0] && (canSpl[1]||canSpl[2]||canSpl[3]||canSpl[4]||canSpl[5])))return;
    if (unsigned(canSpl[0])+canSpl[1]+canSpl[2]+canSpl[3]+canSpl[4]+canSpl[5]<2)return;
  }
  if (uses(s.mode,S|F|P))readNeighbours(s.evidence,left,above,cs,part);''')
 put(src/f,s)
 f='Lib/CommonLib/E10Models.inl';s=read0(f)
 put(src/f,s[:s.rindex('#endif')]+codegen(used)+'#endif\n')
 for f in ['Lib/EncoderLib/VLCWriter.cpp','Lib/DecoderLib/VLCReader.cpp','App/EncoderApp/encmain.cpp']:put(src/f,read0(f).replace('FD2','NJ1'))
 write(proj/'NJ1-modes.csv',deck);write(proj/'NJ1-banks.csv',used)
if __name__=='__main__':produce(modes,get('banks'),8)
