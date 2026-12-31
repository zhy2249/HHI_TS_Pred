from foundation import *
from emitS import field,med,lite,decl
s1=r/'versions/S1/HHI/source/Lib'
lib=w/'source/Lib'
core='CommonLib/'
def put(f,z):
    p=lib/f
    if (s1/f).exists():assert p.read_text()in [(s1/f).read_text(),z],f
    p.write_text(z)
def edit(f,d):
    text=(s1/f).read_text()
    for k,v in d:
        assert text.count(k)==1,(f,k)
        text=text.replace(k,v)
    put(f,text)
def emit():
    freeze=json.loads((r/'fresh/freeze.json').read_text())
    for name,h in freeze['hashes'].items():assert sha(w/name)==h,name
    edit(core+'Atg85Config.h',[('profiles=4;','profiles=7;'),('JVET_BJUT_ATG_E9 > 4','JVET_BJUT_ATG_E9 > 7'),('JVET_BJUT_ATG_E9 3','JVET_BJUT_ATG_E9 6'),('revision[]="S1"','revision[]="S2"')])
    edit(core+'AtgPath.h',[('texture9[25]','texture9[74]')])
    for f in ['DecoderLib/CABACReader.cpp','EncoderLib/CABACWriter.cpp']:
        edit(f,[('Atg9::sample(cs,partitioner,path83.texture9);','Atg9::sample(cs,partitioner,path83.texture9,path83.mode>=16);')])
    f=core+'Atg9Observe.h'
    s=(s1/f).read_text().replace('uint16_t *t)','uint16_t *t,bool rich)').replace('fill_n(t,25,','fill_n(t,rich?74:25,')
    s=s[:s.rindex('\n} //') if '} //'in s else s.index('\n\n}\n}\n#endif')]
    s=s.rstrip()+'\n  if(!rich)return;\n'+(t/'mask2.inc').read_text()+'\n}\n} // namespace Atg9\n#endif\n'
    put(f,s)
    edit(core+'Atg9Predict.h',[('#include "Atg9Compact.h"','#include "Atg9Compact.h"\n#include "Atg9Temporal.h"'),('  if (p.mode>12)', '  if (p.mode>=16) return conditional(p,c,g,r,m,previous,model);\n  if (p.mode>12)')])
    fullTable='''// S2. The first branch uses the previously frozen S1 cells for intra slices.
// The second set of thresholds is conditional on a non-intra slice.
#pragma once
#include "Atg9Compact.h"
namespace Atg9 {
'''
    body='';switches=['',''];inventory=[]
    for temporal in (False,True):
        for g in range(20):
            if g==12 or (temporal and g==13):continue
            high,mid,low=(6,2,0)if g==13 else(12,med[g],lite[g] if temporal else 0)
            folder='temporal' if temporal else 'projection'
            name=f'{"motion" if temporal else "base"}Family{g}'
            modes={}
            for line in (r/f'{folder}/{g}.fit').read_text().splitlines():
                a=list(map(int,line.split()));k,i,depth=a[:3];assert k==g
                if i>=high:continue
                flags=[]
                for j in range(depth):
                    z,h=a[3+2*j:5+2*j]
                    expr=f'p.texture9[{z-235}]' if 267<=z<309 else field(z)
                    flags.append(f'(unsigned(({expr})>{h})<<{j})')
                vals=a[3+2*depth:];assert len(vals)==1<<depth
                table=('T' if temporal else 'L')+f'{g}_{i}'
                if temporal:fullTable+=f'inline constexpr int8_t {table}[]={{'+','.join(map(str,vals))+'};\n'
                level=0 if i<low else 1 if i<mid else 2
                modes.setdefault(level,[]).append(table+'['+' | '.join(flags)+']')
                inventory.append(dict(temporal=int(temporal),group=g,term=i,depth=depth,bytes=len(vals),high=1,med=int(i<mid),lite=int(i<low)))
            if not modes:continue
            switches[temporal]+=f'    case {g}:return {name}(p,c,r,m,previous,model);\n'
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
            for k,z in modes.items():
                cond=['','if (p.mode<=17) ','if (p.mode==16) '][k]
                body+='  '+cond+'s+='+'+\n    '.join(z)+';\n'
            body+='''  const int v=(23*s+(s<0?-32:32))/64;
  return v ? AtgE4::odds[(48+std::clamp(v,-48,48))*512 + m] : m;
}
'''
    body+='''template<class Model>
inline unsigned conditional(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  if(g==12 || (p.mode==18 && (!p.a.inter || g==13))) return m;
  if(p.a.inter && g!=13)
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
    put(core+'Atg9Temporal.h',fullTable+body)
    save(r/'table2.csv',inventory)
    for k in ['high','med','lite']:print(k,sum(x[k]*x['bytes']for x in inventory),sum(x[k]for x in inventory))
if __name__=='__main__':emit()
