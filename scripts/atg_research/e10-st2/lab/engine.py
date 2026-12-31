from patch import *
src=proj/'source';cm=src/'Lib/CommonLib'
def block(x,a,b,s):
 l=x.index(a);j=x.index(b,l)
 return x[:l]+s+x[j:]
def wrapper():
 ref=root.parent/'e10-st1/ST1_release/HHI'
 oldzip=root.parent/'e10-st1/source.zip'
 assert sha(oldzip)=='1e5f408b4abb2b60c587cf368e776910523f15e764640679b74430bbdc413b1a'
 for a in ['cmake','thirdparty','models','tests','scripts','cfg']:shutil.copytree(ref/a,proj/a,dirs_exist_ok=True)
 for a in ['CMakeLists.txt','CMakePresets.json','Makefile','COPYING','README.md']:shutil.copyfile(ref/a,proj/a)
 with zipfile.ZipFile(oldzip) as z:
  for fname in z.namelist():
   if fname.split('/')[-1] in ('ST1Odds.h','ST1Calibration.h','ST1Scoring.inl'):continue
   f=proj/fname;f.parent.mkdir(parents=True,exist_ok=True)
   b=z.read(fname)
   if b'ST1_SCHEMA' in b:b=b.replace(b'ST1_SCHEMA',b'ST2_SCHEMA')
   f.write_bytes(b)
 def edit(path,fn):
  s=path.read_text();x=fn(s)
  assert x!=s,path;put(path,x)
 edit(cm/'TypeDef.h',lambda s:block(s,'// ST1 single-source tools.','#ifndef __COMMONDEF__','''// E10 ST2 r1: 1 H, 2 S, 4 P, 8 F. Sum the requested bits to select
// a separately trained subset. 0: unmodified retrained Current.
// -1: all families. 0..19: use this model only on that family.
#ifndef JVET_BJUT_ATG_E10_ST2
#define JVET_BJUT_ATG_E10_ST2 15
#endif
#ifndef JVET_BJUT_ATG_E10_ST2_SCOPE
#define JVET_BJUT_ATG_E10_ST2_SCOPE -1
#endif
#define JVET_BJUT_ATG_E10 0
#if JVET_BJUT_ATG_E10_ST2 < 0 || JVET_BJUT_ATG_E10_ST2 > 15 || JVET_BJUT_ATG_E10_ST2_SCOPE < -1 || JVET_BJUT_ATG_E10_ST2_SCOPE > 19 || (!JVET_BJUT_ATG_E10_ST2 && JVET_BJUT_ATG_E10_ST2_SCOPE != -1) || (JVET_BJUT_ATG_E10_ST2 && !CABAC_RETRAINED_INIT) || JVET_BJUT_ATG_E10
#error "Invalid ST2 selection"
#endif
#define ST2_SCHEMA (JVET_BJUT_ATG_E10_ST2 ? 3 : 0)

'''))
 edit(cm/'CommonDef.h',lambda s:block(s,'// Active builds share the same ABI.','}\n#endif\n#endif   // end of #ifndef  __COMMONDEF__','''// ST2 r1 encoders fix a single profile. The research decoder accepts
// all frozen combinations and Current, with no runtime configuration.
extern const unsigned profile, identity;
extern const char revision[];
constexpr unsigned limit = 500;
inline bool validProfile(unsigned x) { return x>=32 && x<=limit && x%32<=20; }
inline unsigned code(unsigned m) { return validProfile(m)?0xE800u+m:0; }
inline unsigned fromCode(unsigned id) { return validProfile(id-0xE800u)?id-0xE800u:0; }
inline int encoderMode() { return int(profile); }
enum Inputs : unsigned { R=1,K=2 };
inline bool uses(unsigned, unsigned) { return false; }
'''))
 edit(cm/'Picture.h',lambda s:re.sub(r'#if ST2_SCHEMA == 1 \|\| ST2_SCHEMA == 3\n.*?#endif\n','',s,flags=re.S))
 edit(cm/'Picture.cpp',lambda s:re.sub(r'#if ST2_SCHEMA == 1 \|\| ST2_SCHEMA == 3\n.*?#endif\n','',s,flags=re.S))
 def changes(x):
  x=block(x,'// Active slice references, borrowed','  unsigned mode=0;','struct State\n{\n')
  x=x.replace('  uint16_t texture9[144]{};\n','')
  x=block(x,'  int16_t bias[6]', '};\n} // namespace e10\n#endif\n#endif','''  unsigned run(unsigned c, unsigned raw, const BinProbModel_Std &m);
  inline void advance(unsigned c, unsigned raw, unsigned, unsigned y) {
    if ((mode/32)&1) memory.observe(c,raw,y);
    else if (!seenNode) memory.tick=1;
  }
''')
  return x
 edit(cm/'Contexts.h',changes)
 edit(cm/'Contexts.cpp',lambda s:replace(s,'#include "ST1Scoring.inl"','#include "ST2Model.inl"'))
 edit(cm/'ContextModelling.cpp',lambda s:spatial(s,False))
 for lib,n in [('DecoderLib','CABACReader'),('EncoderLib','CABACWriter')]:
  f=src/'Lib'/lib/(n+'.cpp')
  edit(f,lambda s:s.replace('    std::fill_n(p.texture9, 144, uint16_t(0));','').replace('if(p.mode==8)','if((p.mode/32)&4)'))
 edit(src/'Lib/DecoderLib/VLCReader.cpp',lambda s:s.replace('ST1 identity mismatch','ST2 identity mismatch').replace('requires ST1 support','requires ST2 support').replace('msg(INFO,"EXPERIMENT: %s identity=0x%04X\\n",e10::revision,e10::code(pcSPS->m_e10Mode));','msg(INFO,"EXPERIMENT: %s mask=%u scope=%d identity=0x%04X\\n",e10::revision,pcSPS->m_e10Mode/32,int(pcSPS->m_e10Mode%32)-1,e10::code(pcSPS->m_e10Mode));'))
 edit(src/'App/EncoderApp/encmain.cpp',lambda s:s.replace('EXPERIMENT: %s identity=0x%04X\\n",e10::revision,e10::identity','EXPERIMENT: %s mask=%u scope=%d identity=0x%04X\\n",e10::revision,e10::profile/32,int(e10::profile%32)-1,e10::identity'))
 for name in ['features.h','snapshot.h','odds.h']:
  put(cm/('ST2'+name),(lab/name).read_text().replace('"snapshot.h"','"ST2snapshot.h"'))
def generate():
 starts=[];ns=[];forest=[];stat=[]
 for m0 in range(1,16):
  for g in range(20):
   f=root/'models'/f'{m0}_{g}.txt';v=f.read_text().splitlines()
   n,L=map(int,v[0].split());assert len(v)==1+L
   starts.append(len(forest));ns.append(n)
   nodes0=[list(map(int,a.split()))for a in v[1:]]
   def walk(idx,dep):
    cut,k,j=nodes0[idx];assert dep<=5
    if k==255:
     assert abs(j-128)<=96
     return idx+1,dep
    a=k&127;mask=(0 if a<2 else 1 if a<34 else 2 if a<58 else 4 if a<84 else 8)
    assert (mask==0 and dep!=0)or mask&m0
    assert a<100 and 0<=cut<4096
    nxt,b=walk(idx+1,dep+1);assert nxt==idx+j
    end,c=walk(nxt,dep+1)
    return end,max(b,c)
   at=0;depth=0;leaves=0;used=set();equal=0
   for j in range(n):
    last=at
    at,k=walk(at+1,0)
    assert at==last+nodes0[last][2];depth+=k
    for _,key,offset in nodes0[last+1:at]:
     if key==255:leaves+=1
     else:used.add(key&127);equal+=int(bool(key&128))
   assert at==L
   stat.append(dict(mask=m0,model=codes[m0],family=g,syntax=names[g],trees=n,leaves=leaves,tests=L-n-leaves,equalities=equal,max_checks=depth,bank_B=4*L,variables=len(used),ids=' '.join(map(str,sorted(used))),sha256=sha(f)))
   forest+=nodes0
 def items(values):return ','.join(map(str,values))
 def group(k,a,l):return ',\n'.join(k(a[i:i+l])for i in range(0,len(a),l))
 code='''// E10 ST2 r1, frozen from 32 Current training windows. Generated by engine.py.
#include "ST2features.h"
#include "ST2odds.h"
namespace e10 {
const unsigned profile=JVET_BJUT_ATG_E10_ST2*32 + JVET_BJUT_ATG_E10_ST2_SCOPE+1;
const unsigned identity=0xE800u+profile;
const char revision[]="E10-ST2-r1";
namespace {
constexpr unsigned bankStart[300]={%s};
constexpr uint8_t counts[300]={%s};
constexpr st2::Node forest[]={
%s
};
}
unsigned State::run(unsigned c,unsigned raw,const BinProbModel_Std&){
 const unsigned group=families[c];
 if(mode%%32 && group+1!=mode%%32)return raw;
 const unsigned mask=mode/32,index=(mask-1)*20+group;
 const unsigned n=counts[index];
 if(!n)return raw;
 st2::Snapshot z;
 st2::snapshot(z,*this,mask);
 if((mask&8)&&!(mask&2))z.sp[23]=uint16_t((a.lw0!=0)+2*(a.aw0!=0));
 st2::Vector x;
 if(!st2::materialise(x,z,families,memory.history,memory.last,memory.tick,c,raw,mask))return raw;
 unsigned taps=0;
 int d=st2::score<false>(forest+bankStart[index],n,x,taps);
 return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2);
}
} // namespace e10
'''%(group(items,starts,16),group(items,ns,20),group(items,['{'+items(r)+'}'for r in forest],12))
 put(cm/'ST2Model.inl',code)
 write(tables/'banks.csv',stat)
 log('model',len(forest),sum(ns),sha(cm/'ST2Model.inl'))
if __name__=='__main__':
 if 'wrapper'in sys.argv:wrapper()
 if 'model'in sys.argv:generate()
