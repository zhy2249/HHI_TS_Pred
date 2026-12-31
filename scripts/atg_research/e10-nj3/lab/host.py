from play import *
src=proj/'source'
def original(f):return (origin/'source'/f).read_text()
def init():
 proj.mkdir(exist_ok=True)
 for t in ['source','cfg','cmake','thirdparty','models','tests','scripts']:
  if not(proj/t).exists():shutil.copytree(origin/t,proj/t,ignore=shutil.ignore_patterns('keystore') if t!='scripts'else lambda d,fs:[k for k in fs if not k.endswith(('.h','.cpp','.hpp'))])
 for t in ['Makefile','COPYING','CMakeLists.txt','CMakePresets.json']:shutil.copyfile(origin/t,proj/t)
def m30part():
 s=(G/'HHI/source/Lib/CommonLib/E10Models.inl').read_text()
 source=s.split('alignas(64) constexpr uint8_t njShared[][32]={\n')[-1].split('\n};')[0].splitlines()
 sel={j:line for j,line in enumerate(source) if re.search(r'// (S05|K06) ',line)}
 assert len(sel)==56
 index={n:i for i,n in enumerate(sel)}
 cases=s.split('unsigned State::njLearned(',1)[1]
 text='namespace e10 {\nnamespace {\nalignas(64) constexpr uint8_t njShared[][32]={\n'+'\n'.join(sel.values())+'\n};\n'
 text+='template<unsigned Step>'+s.split('template<unsigned Step>',1)[1].split('unsigned State::njLearned(')[0]
 text+='unsigned State::njThirty(unsigned item,unsigned c,unsigned raw,const BinProbModel_Std&m)const\n{\n  switch(item){\n'
 for t,id0 in enumerate([1064,1113,1114,1115]):
  piece=cases.split('  case '+str(id0)+':',1)[1].split('  case ',1)[0]
  piece=re.sub(r'(njCell<\d+>\()(\d+),',lambda x:x[1]+str(index[int(x[2])])+',',piece)
  text+=f'  case {t}:'+piece
 return text+'  default:return raw;\n  }\n}\n}\n'
def desc():
 r=[];ab0=[];flags=[]
 for q in plan:
  u=list(map(int,q['route'].split()));assert len(u)==21
  r.append('{'+','.join(map(str,u))+'}')
  # All compared versions have the same state acquisition boundaries.
  ab0.append(str(8+4*int(q['trace'])))
  flags.append('511')
 return f'''constexpr unsigned limit={len(plan)};
inline constexpr uint16_t ids[limit+1]={{0,{','.join(q['sps']for q in plan)}}};
inline constexpr uint8_t familyRoute[limit+1][21]={{
 {{}},
 '''+',\n '.join(r)+'''
};
inline unsigned code(unsigned m){return m<=limit?ids[m]:0;}
inline unsigned fromCode(unsigned id){for(unsigned i=1;i<=limit;i++)if(ids[i]==id)return i;return 0;}
constexpr unsigned encoderMode(){return JVET_BJUT_NJ3_MODE;}
enum Inputs : unsigned {P=1,H=2,S=4,F=8,A=16,K=32,V=64,R=128,M=256};
inline bool uses(unsigned m,unsigned flags){return m && (flags&511u);}
inline constexpr unsigned providers[limit+1]={0,'''+','.join(ab0)+'};\n'
def body():
 pack4=[];pack8=[];codes=[]
 for m in get('banks'):
  f,cap,bits,v=model(m['file']);source=pack4 if bits==4 else pack8;offset=len(source)
  for i,r in enumerate(v):
   x=r[7:];assert 0<=min(x)and max(x)<2**bits
   if bits==4:p0=[x[q]+16*x[q+32]for q in range(32)]
   else:
    assert r[6]==128
    p0=[q-128 for q in x]
   source.append('  {'+','.join(map(str,p0))+'}, // '+m['file']+' '+inv[f][r[0]]['name'])
  for task in range(ntag[f]):
   selected={r[0]:(j,task,r)for j,r in enumerate(v)if r[1+task]}
   text=f"  case {int(m['bank'])*4+task}: // {m['file']}, task {task+1}\n  {{\n    [[maybe_unused]]constexpr int task={task};\n"
   text+='    int s0=0,s1=0,s2=0,s3=0;\n    [[maybe_unused]]const bool wide=!(this->a.qp>0&&this->a.qp<=94);\n'
   def literal(j,r):
    k,tag,x=selected[j];weight=x[tag+1]*x[5]
    index=offset+k
    q=f"nj3Nibble({index},{r['formula']})"if bits==4 else f"nj3Byte[{index}][{r['formula']}]"
    if bits==4:q='('+q+'-'+str(x[6])+')'
    expr=f"s{k%4} {'+='if weight>0 else'-='} {abs(weight)}*{q};"
    use=[]
    if r['gate']=='A':use.append('this->a.inter')
    if k>=cap:use.append('wide')
    if use:expr='if('+'&&'.join(use)+') '+expr
    return expr
   text+=block(f,list(selected),literal)
   text+='    return finish(raw,(s0+s1)+(s2+s3));\n  }\n'
   codes.append(text)
 return '''namespace e10 {
namespace {
// One stored row per physical table. Different tasks supply signed, constant power-of-two gains.
alignas(64) constexpr uint8_t nj3Packed[][32]={
'''+'\n'.join(pack4)+'''
};
alignas(64) constexpr int8_t nj3Byte[][64]={
'''+'\n'.join(pack8)+'''
};
inline int nj3Nibble(unsigned i,unsigned x){return (nj3Packed[i][x&31]>>((x>>5)*4))&15;}
}
unsigned State::nj3(unsigned id,[[maybe_unused]] unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m)const
{
  switch(id){
'''+''.join(codes)+'''  default:return raw;
  }
}
} // namespace e10
'''
def create():
 init()
 f='Lib/CommonLib/TypeDef.h';s=original(f)
 s=s[:s.index('// FD2. Frozen')]+f'''// NJ3 - select an entry in NJ3-modes.csv. Zero restores the retrained Current.
#ifndef JVET_BJUT_NJ3_MODE
#define JVET_BJUT_NJ3_MODE 30
#endif
#if JVET_BJUT_NJ3_MODE<0 || JVET_BJUT_NJ3_MODE>{len(plan)}
#error Invalid NJ3 mode
#endif
#define JVET_BJUT_ATG_E10 (JVET_BJUT_NJ3_MODE ? 3 : 0)
'''+s[s.index('#if JVET_BJUT_ATG_E10 < 0'):]
 put(src/f,s)
 f='Lib/CommonLib/CommonDef.h';s=original(f)
 put(src/f,s[:s.index('constexpr unsigned limit=210;')]+desc()+s[s.index('\n}',s.index('inline constexpr unsigned providers'))+1:])
 f='Lib/CommonLib/Contexts.h';s=original(f)
 s=s[:s.index('  unsigned run(unsigned c,')]+'''  unsigned njThirty(unsigned item,unsigned c,unsigned raw,const BinProbModel_Std&m)const;
  unsigned nj3(unsigned id,unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m)const;
  unsigned run(unsigned c,unsigned raw,const BinProbModel_Std &m){
    const unsigned g=families[c];
    const unsigned item=fd2::partid(c,unsigned(std::clamp(int(a.kind)-1,0,3)));
    const unsigned selected=familyRoute[mode][item];
    if(!selected)return raw;
    if(selected==1)return g!=12?additive(g,c,raw,m):raw;
    if(selected==2)return njThirty(item,c,raw,m);
    const unsigned task=item<7?item-4:item<10?item-7:item<13?item-10:item<17?item-13:item-17;
    return nj3(4*selected+task,g,c,raw,m);
  }
'''+s[s.index('  void advance(unsigned c,unsigned r,unsigned row,unsigned y) {'):]
 s=replace(s,'    if(slot>=0)adjust[slot].observe(feature,row,y);','    (void)row; // NJ3 has no additional probability feedback.')
 put(src/f,s)
 f='Lib/CommonLib/E10Models.inl'
 put(src/f,inl[:inl.rindex('#endif')]+m30part()+body()+'#endif\n')
 for f in ('Lib/EncoderLib/VLCWriter.cpp','Lib/DecoderLib/VLCReader.cpp','App/EncoderApp/encmain.cpp'):
  put(src/f,original(f).replace('FD2','NJ3').replace('BVI-R1','NJ3-BVI'))
 for f in ('modes','links','banks'):shutil.copyfile(tables/(f+'.csv'),proj/('NJ3-'+f+'.csv'))
if __name__=='__main__':create()
