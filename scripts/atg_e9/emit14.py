"""S14 generation for a fixed policy roster on the isolated S13R1 snapshot."""
from emitS import *
import re
base=r/'versions/S13R1/HHI'
lib='source/Lib/'
com=lib+'CommonLib/'
modes={26:'merge',27:'both',28:'plain',29:'delta',30:'peak'}
def edit(k,items):
    old=(base/k).read_text()
    new=old
    for a,b in items:
        assert new.count(a)==1,(k,a)
        new=new.replace(a,b)
    assert (w/k).read_text() in (new,old)
    (w/k).write_text(new)
def add(p,s):
    assert not p.exists()or p.read_text()==s,p
    p.write_text(s)
def kernels():
    # Take the identical field expressions from the validated previous exporter.
    s=(t/'model13.py').read_text()
    k=s.index('    lookup={}');j=s.index('    start=r',k)
    s=s[:k]+s[j:s.index("    kernels=''",j)]+'    return features,start\n'
    q={};exec(s,q)
    features,pre=q['model']()
    h='''// S14: one direct row for each dynamic family. Intra corrections condition on CP3.
#pragma once
#include "AtgPath.h"
#include "AtgE4.h"
namespace AtgJoint14 {
'''
    tables='';info=[]
    for folder,family in [('compact14B','Inter'),('residual14A','Intra'),('center14','Center')]:
        small=family=='Center'
        for g in ([0,1,2,3,10]if small else [12,13]):
            total=set();terms=[]
            for line in (r/folder/f'{g}.fit').read_text().splitlines():
                a=list(map(int,line.split()))
                u,k,b=a[:3];assert u==g and k==len(terms)and 0<b<=6
                adr=[]
                for j in range(b):
                    key,v=a[3+2*j:5+2*j]
                    if not small:
                        assert features[key]is not None and key not in (39,41,52,58,59,60,61,67,68,76,77)
                        expr='f'+str(key);total.add(key)
                    elif 235<=key<478:
                        assert key-235 in (74,75,89,90,91,92)
                        expr=f'p.texture9[{key-235}]'
                    else:expr=field(key)
                    adr.append(f'(unsigned(({expr})>{v})<<{j})')
                name=f'tab14{family}_{g}_{k}'
                vals=a[3+2*b:];assert len(vals)==1<<b
                h+=f'inline constexpr int8_t {name}[]={{'+','.join(map(str,vals))+'};\n'
                info.append(dict(bank=family,group=g,table=k,bytes=len(vals),decisions=b))
                terms.append(name+'['+' | '.join(adr)+']')
            body=pre
            if small:
                body=body.split('  [[maybe_unused]] const int X=')[0]
                assert 'const int X=' not in body
            else:
                for key in sorted(total):body+=f'  const int f{key}=int({features[key]});\n'
            body=body.replace('  const ','  [[maybe_unused]] const ')
            tables+=f'template<class Model> inline int code{family}{g}({decl})\n'+'{\n'+body+'  return '+'+\n    '.join(terms)+';\n}\n'
    h+=tables
    h+='''template<class Model>
inline unsigned center(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  int s;
  switch (g) {
'''
    for g in [0,1,2,3,10]:h+=f'    case {g}: s=codeCenter{g}(p,c,r,m,previous,model);break;\n'
    h+='''    default: return m;
  }
  const int d=(23*s+(s<0?-32:32))/64;
  return AtgE4::odds[(48+std::clamp(d,-48,48))*512+m];
}
template<class Model>
inline unsigned intra(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  const int d=(g==12 ? codeIntra12(p,c,r,m,previous,model) : codeIntra13(p,c,r,m,previous,model));
  return AtgE4::odds[(48+std::clamp(d,-48,48))*512+m];
}
template<class Model>
inline unsigned inter(AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned previous,const Model&model)
{
  if(p.mode==39)return r;
  int step=AtgE4::delta(c,p.history,4);
  if(p.mode==37 || p.mode==41){
    step+=g==12 ? codeInter12(p,c,r,r,previous,model) : codeInter13(p,c,r,r,previous,model);
    p.pending14=step;
    step=p.joint14[g-12].output(step);
  }
  return AtgE4::odds[(48+step)*512+r];
}
} // namespace AtgJoint14
'''
    save(r/'table14.csv',info)
    return h
def prepare():
    code=kernels()
    add(c/'Atg9Joint.h',code)
    add(c/'Atg9Calibration.h',(t/'coherence14.h').read_text())
    edit(com+'Atg85Config.h',[('profiles=25;','profiles=30;'),('JVET_BJUT_ATG_E9 > 25','JVET_BJUT_ATG_E9 > 30'),('revision[]="S13R1"','revision[]="S14"')])
    edit(com+'AtgPath.h',[('#include "Atg83Calibration.h"','#include "Atg83Calibration.h"\n#include "Atg9Calibration.h"'),
        ('  uint16_t spectra[4]{};','''  uint16_t spectra[4]{};
  AtgJoint14::Calibrator joint14[2]{};
  int pending14=0;'''),
        ('        case 33: case 34:', '''        case 39: case 40: tier=(regular && previous<32) ? 3:(broad ? 7:9);break;
        case 41:
        case 33: case 34:'''),
        ('        case 35: tier=', '        case 37: case 38:\n        case 35: tier=')])
    edit(com+'Atg9Paired.h',[('p.mode!=33 && p.mode!=34 && p.budget9.tier!=3','p.mode!=33 && p.mode!=34 && p.mode!=41 && p.budget9.tier!=3')])
    edit(com+'Atg9Cheap.h',[('#include "Atg9Relative.h"','#include "Atg9Relative.h"\n#include "Atg9Joint.h"'),
        ('  const auto tier=p.budget9.tier;','''  const auto tier=p.budget9.tier;
  if(tier==9)return AtgJoint14::center(p,c,g,r,m,previous,model);''')])
    edit(com+'Atg9Observe.h',[('  std::fill_n(t,106,uint16_t(0));','''  if(tier==9){
    // This tier never reads a pixel. Zero all and only its six live entries.
    t[74]=t[75]=t[89]=t[90]=t[91]=t[92]=0;
    const auto &sl=*cs.slice;
    if(sl.isIntra()||!sl.m_numRefIdx[RPL0]||!isLuma(part.chType))return;
    const auto *p=sl.getRefPic(RPL0,0);
    if(!p||p->isRefScaled(cs.pps))return;
    const auto &map=p->labels9;
    if(map.poc!=p->m_poc||map.cells.empty())return;
    const auto &q=part.currArea().Y();
    const unsigned key=map.get(q.x+(q.width>>1),q.y+(q.height>>1));
    const unsigned area=key>>4,cls=key&15;
    if(!area)return;
    const unsigned freq=cls<4?0:1+((cls-4)%6);
    const unsigned now=Atg83::bits(q.width)+Atg83::bits(q.height)-1;
    t[74]=area;t[75]=32+now-area;t[89]=cls;t[90]=freq;
    t[91]=32+2*freq-area;t[92]=area+2*freq;
    return;
  }
  std::fill_n(t,106,uint16_t(0));''')])
    edit(com+'Atg85.h',[
       ('  // The Sig bank is never consulted','''  if (p.mode>=37 && p.a.inter && (g==12 || (g==13 && (p.mode==37 || p.mode==41))))
  {
    const unsigned last=p.lastRow;
    p.lastRow=r;
    return AtgJoint14::inter(p,c,g,r,last,model);
  }
  // The Sig bank is never consulted'''),
       ('      if(p.mode>=33)return Atg9::spectrum(p,c,g,r,q,previous,model);','''      if(p.mode>=37)return p.a.inter ? q : AtgJoint14::intra(p,c,g,r,q,previous,model);
      if(p.mode>=33)return Atg9::spectrum(p,c,g,r,q,previous,model);'''),
       ('    p.history=AtgE4::advance(p.history,c,y);\n    return;','''    if(p.mode==37 || p.mode==41)p.joint14[0].commit(r,y,p.pending14);
    p.history=AtgE4::advance(p.history,c,y);
    return;
  }
  if(g==13 && (p.mode==37 || p.mode==41) && p.a.inter)
  {
    p.joint14[1].commit(r,y,p.pending14);
    p.history=AtgE4::advance(p.history,c,y);
    return;''')])
    for fn in ['EncoderLib/CABACWriter.cpp','DecoderLib/CABACReader.cpp']:
        edit(lib+fn,[('sp13->mode==33 || sp13->mode==36','sp13->mode==33 || sp13->mode==36 || sp13->mode==37 || sp13->mode==41')])
    series=[t/x for x in ['emit14.py','learn14.cpp','learn14c.cpp','learn14d.cpp','coherence14.h','price14.cpp','price14b.cpp','price14c.cpp','price14d.cpp','radius13.hpp','hazard13.hpp','model13.py']]+[r/'freeze13.json',r/'table14.csv',c/'Atg9Joint.h']
    for d in ('compact14B','center14','residual14A'):series+=sorted((r/d).glob('*.fit'))
    freeze=dict(version='S14',profiles=modes,fit=['fit','transfer'],development=['main','classB','history','dev32'],later_check=['extra','hold','unseen32','freshB','market'],previously_seen_in_other_generations=True,hashes={str(p.relative_to(w)):sha(p)for p in series})
    add(r/'freeze14.json',json.dumps(freeze,indent=2)+'\n')
    script=(t/'build13r.sh').read_text().replace('S13R1','S14').replace('lock13','lock14').replace('incomplete13','incomplete14').replace('freeze13.json','freeze14.json')
    (t/'build14.sh').write_text(script)
    print('profiles',modes,sha(c/'Atg9Joint.h'))
if __name__=='__main__':prepare()
