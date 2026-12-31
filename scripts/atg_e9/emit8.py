"""S8 implements frozen global choices. S3 is an immutable baseline, not a build dependency."""
from emit3 import sparse
from emitS import *
from collections import defaultdict
ref=r/'versions/S3/HHI'
lib='source/Lib/'
core=lib+'CommonLib/'
def src_of(k):return (ref/k).read_text()
def put(k,new):
    p=w/k
    if p.exists():assert p.read_text()in [new,src_of(k) if (ref/k).is_file() else ''],k
    p.write_text(new)
def edit(k,pairs):
    s=src_of(k)
    for a,b in pairs:
        assert s.count(a)==1,(k,a)
        s=s.replace(a,b)
    put(k,s)
def generate_code():
    extra='''// S8. Each feature is computed once per node. Only the signalled global model is evaluated.
#pragma once
#include "Atg9Relative.h"
namespace Atg9 {
'''
    definitions='';entries=[];cases=''
    for g in range(20):
        if g in (12,13):continue
        body=''
        for component,folder,letter in [('tag','taggedB','G'),('transport','move8','W'),('joint','union8','J')]:
            maps=[[],[]]
            for row8 in (r/f'{folder}/{g}.fit').read_text().splitlines():
                q=list(map(int,row8.split()))
                group,j,depth=q[:3]
                assert g==group and 0<depth<=6
                level=int(j>=sparse[g])
                table=letter+f'8_{g}_{j}'
                flags=[]
                for k in range(depth):
                    num,cut=q[3+2*k:5+2*k]
                    expr=f'p.texture9[{num-235}]' if 267<=num<379 else field(num)
                    flags.append(f'(unsigned(({expr})>{cut})<<{k})')
                vals=q[3+2*depth:]
                assert len(vals)==(1<<depth)and min(vals)>=-128 and max(vals)<=127
                extra+=f'inline constexpr int8_t {table}[]={{'+','.join(map(str,vals))+'};\n'
                maps[level].append(table+'['+' | '.join(flags)+']')
                entries.append(dict(g=g,source=component,term=j,depth=depth,bytes=len(vals),p10=int(not level and component=='joint'),p11=int(not level),p12=1,p13=int(not level and component=='tag')))
            if component=='tag':body+='  if (p.mode!=21)\n  {\n'
            if component=='joint':body+='  }\n'
            for k,z in enumerate(maps):
                if z:body+=('  'if component=='joint'else'    ')+('if (p.mode==23) 'if k else '')+component+'+='+'+\n      '.join(z)+';\n'
            if component=='tag':body+='    if (p.mode==24) return tag;\n'
        cases+=f'    case {g}:s=unionFamily{g}(p,c,r,m,previous,model);break;\n'
        definitions+=f'template<class Model> inline int unionFamily{g}({decl})\n'
        definitions+='''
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
  int tag=0,transport=0,joint=0;
'''+body+'''  return p.mode==21 ? joint : (tag+transport+2*joint)/4;
}
'''
    definitions+='''template<class Model>
inline unsigned paired(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  if(g==12 || g==13) return m;
  if(!p.a.inter) return relative(p,c,g,r,m,previous,model);
  int s=0;
  switch(g)
  {
'''+cases+'''    default:return m;
  }
  const int v=(23*s+(s<0?-32:32))/64;
  return v ? AtgE4::odds[(48+std::clamp(v,-48,48))*512 + m] : m;
}
} // namespace Atg9
'''
    put(core+'Atg9Paired.h',extra+definitions)
    entries.extend(dict(g=q['g'],source='intra',term=q['term'],depth=q['depth'],bytes=int(q['bytes']),p10=1,p11=1,p12=1,p13=1) for q in rows(r/'table3.csv')if int(q['inter'])==0)
    save(r/'table8.csv',entries)
    for j in range(10,14):print('profile',j,sum(a[f'p{j}']*a['bytes']for a in entries),'bytes')
def modes():
    edit(core+'Atg85Config.h',[('profiles=9;','profiles=13;'),('JVET_BJUT_ATG_E9 > 9','JVET_BJUT_ATG_E9 > 13'),('JVET_BJUT_ATG_E9 8','JVET_BJUT_ATG_E9 10'),('revision[]="S3"','revision[]="S8"')])
    edit(core+'AtgPathConfig.h',[("""  if (e9 && (*e9 < '0' || *e9 > '0'+Atg9::profiles || e9[1] || s || newMode || lite)) return -1;
  const int profile = e9 ? *e9-'0' : (s || newMode || lite ? 0 : JVET_BJUT_ATG_E9);""","""  int profile = s || newMode || lite ? 0 : JVET_BJUT_ATG_E9;
  if (e9)
  {
    if (s || newMode || lite || *e9<'0' || *e9>'9') return -1;
    profile = *e9-'0';
    if (e9[1])
    {
      if (!profile || e9[1]<'0' || e9[1]>'9' || e9[2]) return -1;
      profile=10*profile+(e9[1]-'0');
    }
    if (unsigned(profile)>Atg9::profiles) return -1;
  }""")])
    edit(core+'AtgPath.h',[('texture9[74]','texture9[144]')])
    edit(core+'Atg9Predict.h',[('#include "Atg9Relative.h"','#include "Atg9Relative.h"\n#include "Atg9Paired.h"'),('  if (p.mode>=19) return relative(', '  if (p.mode>=21) return paired(p,c,g,r,m,previous,model);\n  if (p.mode>=19) return relative(')])
