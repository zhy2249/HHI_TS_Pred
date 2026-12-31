"""S10. Stencil reduction is predeclared. Each low-cost model can access only its own source."""
from emit3 import sparse
from emitS import *
base=r/'versions/S9/HHI'
lib='source/Lib/'
com=lib+'CommonLib/'
modes={18:'pair',19:'range',20:'pairLite',21:'metadata'}
def source(path):return (base/path).read_text()
def edit(path,pairs):
    text=source(path)
    for k,v in pairs:
        assert text.count(k)==1,(path,k[:92])
        text=text.replace(k,v)
    dst=w/path
    assert dst.read_text() in (source(path),text)
    dst.write_text(text)
def generate10():
    header='''// S10. Only causal node tags and the selected sparse samples are visible in the cheap model.
#pragma once
#include "Atg9Relative.h"
namespace Atg9 {
'''
    sections='';stats=[]
    for folder,branch,variant in [('coarse10','label',2),('cheap10A','single',4),('cheap10B','pair',7)]:
        allowed=set(range(74,106))
        if variant!=2:allowed.update([0,1,12,32,36,44])
        if variant==7:allowed.update([4,6,19,20,21,22,23,24,34,35,38,39,41,46,47,61])
        sections+=f'template<class Model> inline int {branch}Code10({decl},unsigned g)' + '''
{
   using std::min;
   using std::max;
   using AtgPath::bucket;
   const auto &a=p.a;
   const auto &e=p.evidence;
   const auto fast=model.getStateUsed();
   const auto slow=model.getState();
   [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
   [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
   switch(g) {
'''
        for group in range(20):
            if group in (12,13):continue
            refs=[]
            for line in (r/folder/f'{group}.fit').read_text().splitlines():
                x=list(map(int,line.split()))
                g,k,n=x[:3]
                if k>=sparse[g]:continue
                assert group==g and 0<n<=6
                keys=[]
                for j in range(n):
                    a,b=x[3+2*j:5+2*j]
                    if 235<=a<478:
                        assert a-235 in allowed,(variant,a-235)
                        expr=f'p.texture9[{a-235}]'
                    else:expr=field(a)
                    keys.append(f'(unsigned(({expr})>{b})<<{j})')
                values=x[3+2*n:]
                assert len(values)==1<<n
                label=f'{branch}10_{g}_{k}'
                header+=f'inline constexpr int8_t {label}[]={{'+','.join(map(str,values))+'};\n'
                refs.append(label+'['+' | '.join(keys)+']')
                stats.append(dict(g=g,tier=variant,term=k,bytes=len(values),tests=n))
            if refs:sections+=f'   case {group}: return '+'+\n      '.join(refs)+';\n'
        sections+='''   default:return 0;
   }
}
'''
    sections+='''template<class Model>
inline unsigned fallback10(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  const auto tier=p.budget9.tier;
  if (tier==8 && g>3 && g!=10) return m;
  const int s=tier==2?labelCode10(p,c,r,m,previous,model,g):
              tier==4?singleCode10(p,c,r,m,previous,model,g):
                      pairCode10(p,c,r,m,previous,model,g);
  const int step=(23*s+(s<0?-32:32))/64;
  return step?AtgE4::odds[(48+std::clamp(step,-48,48))*512+m]:m;
}
} // namespace Atg9
'''
    dest=w/com/'Atg9Cheap.h'
    if dest.is_file():assert dest.read_text()==header+sections
    dest.write_text(header+sections)
    save(r/'table10.csv',stats)
    print('model bytes',[(k,sum(v['bytes']for v in stats if v['tier']==k))for k in (2,4,7)])
def install():
    for line in (base/'E9-SHA256SUMS').read_text().splitlines():
        h,k=line.split('  ',1);assert sha(base/k)==h,k
    generate10()
    edit(com+'Atg85Config.h',[('profiles=17;','profiles=21;'),('JVET_BJUT_ATG_E9 > 17','JVET_BJUT_ATG_E9 > 21'),('JVET_BJUT_ATG_E9 14','JVET_BJUT_ATG_E9 18'),('revision[]="S9"','revision[]="S10"')])
    edit(com+'AtgPath.h',[('        default: tier=visits<64 ? 3:1; break;', '''        case 29: tier=(regular && previous<48) ? 3:7; break;
        case 30: tier=(regular && previous<48) ? 3:4; break;
        case 31: tier=(regular && previous<32) ? 3:(broad ? 7:8); break;
        case 32: tier=(regular && previous<48) ? 3:2; break;
        default: tier=visits<64 ? 3:1; break;''')])
    edit(com+'Atg9Observe.h',[('inline void sample(const CodingStructure',(t/'compact10.inc').read_text()+'\ninline void sample(const CodingStructure')])
    for fn in ('EncoderLib/CABACWriter.cpp','DecoderLib/CABACReader.cpp'):
        edit(lib+fn,[('      Atg9::sample(cs,partitioner,path83.texture9,sampleMode);','''      if(path83.mode>=29 && sampleMode==19)
        Atg9::compactSample(cs,partitioner,path83.texture9,path83.budget9.tier);
      else
        Atg9::sample(cs,partitioner,path83.texture9,sampleMode);''')])
    edit(com+'Atg9Paired.h',[('#include "Atg9Relative.h"','#include "Atg9Relative.h"\n#include "Atg9Cheap.h"'),('    if(p.budget9.tier==5 && g>3 && g!=10)return m;','''    if (p.mode>=29 && p.budget9.tier!=1) return fallback10(p,c,g,r,m,previous,model);
    if(p.budget9.tier==5 && g>3 && g!=10)return m;''')])
    files=[t/'make10.py',t/'price10b.cpp',t/'compact10.inc',r/'freeze9.json',w/com/'Atg9Observe.h',w/com/'Atg9Cheap.h',w/com/'Atg9Paired.h',w/com/'AtgPath.h']
    for name in ['coarse10','cheap10A','cheap10B']:files+=sorted((r/name).glob('*.fit'))
    stamp=dict(source='S10',primary=18,higher_restriction=20,secondary=[19,21],modes=modes,training=['fit','transfer'],development=['history','dev32','main','classB'],hold=['unseen32','freshB'],hashes={str(p.relative_to(w)):sha(p)for p in files})
    dst=r/'freeze10.json'
    text=json.dumps(stamp,indent=2)+'\n'
    if dst.exists():assert text==dst.read_text()
    else:dst.write_text(text)
if __name__=='__main__':install()
