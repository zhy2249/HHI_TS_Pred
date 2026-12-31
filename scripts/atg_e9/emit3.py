"""S3. Fresh, independently selectable modes on the frozen S2 base."""
from emitS import *
from scale3 import kernel
base=r/'versions/S2/HHI/source/Lib'
lib=w/'source/Lib'
sparse=[11,9,8,8,5,8,7,7,3,4,8,2,0,0,3,3,1,2,2,5]
def replace(f,pairs):
    old=(base/f).read_text()
    s=old
    for k,v in pairs:
        assert s.count(k)==1,(f,k)
        s=s.replace(k,v)
    p=lib/f
    assert p.read_text()in (old,s),p
    p.write_text(s)
def write():
    for line in (base.parents[1]/'E9-SHA256SUMS').read_text().splitlines():
        h,k=line.split('  ',1)
        assert sha(base.parents[1]/k)==h
    replace('CommonLib/Atg85Config.h',[('profiles=7;','profiles=9;'),('JVET_BJUT_ATG_E9 > 7','JVET_BJUT_ATG_E9 > 9'),('JVET_BJUT_ATG_E9 6','JVET_BJUT_ATG_E9 8'),('revision[]="S2"','revision[]="S3"')])
    for fn in ['EncoderLib/CABACWriter.cpp','DecoderLib/CABACReader.cpp']:
        replace(fn,[('path83.texture9,path83.mode>=16);','path83.texture9,path83.mode);')])
    obs=kernel.replace('(p[1]?32u-__builtin_clz(unsigned(p[1])):0u)','Atg83::bits(p[1])')
    replace('CommonLib/Atg9Observe.h',[('inline void sample(', 'inline void sampleBase('),('uint16_t *t,bool rich)','uint16_t *t,bool rich,bool relative)'),('if(sl.m_sps->m_tempPartPredEnabledFlag){','if(!relative && sl.m_sps->m_tempPartPredEnabledFlag){'),('} // namespace Atg9',obs+'''
inline void sample(const CodingStructure &cs,const Partitioner &part,uint16_t *t,unsigned mode)
{
  sampleBase(cs,part,t,mode>=16,mode>=19);
  if(mode>=19) projectScale(t);
}
} // namespace Atg9''')])
    replace('CommonLib/Atg85.h',[('  const unsigned v=p.a.inter ? inter(','''#if JVET_BJUT_ATG_E9
  // The Sig bank is never consulted in an S3 inter slice. Keep the causal token and base row.
  if (g==12 && p.mode>=19 && p.a.inter) { p.lastRow=r; return r; }
#endif
  const unsigned v=p.a.inter ? inter('''),('  if (p.mode>=10 && !(c==1223 && p.a.mask==8)) p.response[g].update(r,y);','''#if JVET_BJUT_ATG_E9
  if (g==12 && p.mode>=19 && p.a.inter)
  {
    p.history=AtgE4::advance(p.history,c,y);
    return;
  }
#endif
  if (p.mode>=10 && !(c==1223 && p.a.mask==8)) p.response[g].update(r,y);''')])
    replace('CommonLib/Atg9Predict.h',[('#include "Atg9Temporal.h"','#include "Atg9Temporal.h"\n#include "Atg9Relative.h"'),('  if (p.mode>=16) return conditional(', '  if (p.mode>=19) return relative(p,c,g,r,m,previous,model);\n  if (p.mode>=16) return conditional(')])
    header='''// S3. Fixed profile 8 uses a syntax-specific budget. Profile 9 uses the full inter budget.
#pragma once
#include "Atg9Compact.h"
namespace Atg9 {
'''
    switches=['',''];body='';foot=[]
    for inter in (0,1):
        for g in range(20):
            if g in (12,13):continue
            folder='scaleB'if inter else 'projection'
            name=f'{"relative"if inter else "spatial"}Branch{g}'
            levels=[[],[]]
            for row9 in (r/f'{folder}/{g}.fit').read_text().splitlines():
                q=list(map(int,row9.split()))
                group,j,depth=q[:3]
                if not inter and j>=med[g]:continue
                assert g==group and 0<depth<=6
                level=int(inter and j>=sparse[g])
                table=('R'if inter else 'L')+f'{g}_{j}'
                flags=[]
                for k in range(depth):
                    num,cut=q[3+2*k:5+2*k]
                    expr=f'p.texture9[{num-235}]' if 267<=num<309 else field(num)
                    flags.append(f'(unsigned(({expr})>{cut})<<{k})')
                vals=q[3+2*depth:]
                assert len(vals)==(1<<depth)and min(vals)>=-128 and max(vals)<=127
                if inter:header+=f'inline constexpr int8_t {table}[]={{'+','.join(map(str,vals))+'};\n'
                levels[level].append(table+'['+' | '.join(flags)+']')
                foot.append(dict(inter=inter,g=g,term=j,depth=depth,bytes=len(vals),synth=1-level,rich=1))
            if levels==[[],[]]:continue
            switches[inter]+=f'    case {g}:return {name}(p,c,r,m,previous,model);\n'
            body+=f'template<class Model> inline unsigned {name}({decl})\n'
            body+='''
{
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  int s=0;
'''
            for k,z in enumerate(levels):
                if z:body+='  '+('if (p.mode==20) 'if k else '')+'s+='+'+\n    '.join(z)+';\n'
            body+='''  const int v=(23*s+(s<0?-32:32))/64;
  return v ? AtgE4::odds[(48+std::clamp(v,-48,48))*512 + m] : m;
}
'''
    body+='''template<class Model>
inline unsigned relative(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  if (g==12 || g==13) return m;
  if (p.a.inter)
  {
    switch(g)
    {
'''+switches[1]+'''    default:return m;
    }
  }
  switch(g)
  {
'''+switches[0]+'''    default:return m;
  }
}
} // namespace Atg9
'''
    (c/'Atg9Relative.h').write_text(header+body)
    save(r/'table3.csv',foot)
    for opt in ('synth','rich'):print(opt,sum(x[opt]*x['bytes']for x in foot),'bytes',sum(x[opt]for x in foot),'terms')
    spec=dict(primary='s3_synth',secondary='s3_rich',source='S3',training=['fit','transfer'],development=['history','dev32','main','classB'],hold=['unseen32','freshB'],markers=[0xe918,0xe919],hashes={str(p.relative_to(w)):sha(p)for p in [*sorted((r/'scaleB').glob('*.fit')),*sorted((r/'projection').glob('*.fit')),t/'scale3.py',t/'mix3.cpp',t/'emit3.py',c/'Atg9Relative.h',c/'Atg9Observe.h',c/'Atg85.h']})
    frozen=r/'freeze3.json'
    if frozen.exists():assert json.loads(frozen.read_text())==spec
    else:frozen.write_text(json.dumps(spec,indent=2)+'\n')
if __name__=='__main__':write()
