from deploy11 import *
def bake(tag='H1'):
    seed=R/'versions/B2/HHI'
    lib=P('source/Lib/CommonLib')
    h=lib/'E11'
    serial=R/'analytic/HHI'
    marker=R/'Phys/plan.json'
    freeze=json.loads(marker.read_text())
    f=R/'physics/Aperture.h'
    assert sha(f)==freeze['digest']
    assert sha(seed/'E11-SHA256SUMS')==json.loads((seed.parent/'identity.json').read_text())['pack']
    name,route,sig=next(v for v in freeze['modes'] if v[0]=='physical');assert route==15
    for line in (seed/'E11-SHA256SUMS').read_text().splitlines():
        k,q=line.split('  ',1);rel=P(q);assert sha(seed/rel)==k
        if rel in (lib/'E11Engine.cpp',h/'State.h',h/'Node.h',h/'E11Graph.h',h/'cell.h',h/'source11.h',h/'Observation.h'):continue
        if not (serial/rel).is_file():
            (serial/rel).parent.mkdir(exist_ok=True,parents=True)
            shutil.copy2(seed/rel,serial/rel)
        assert sha(serial/rel)==k
    def storefile(q,s):
        if not (serial/q).exists()or(serial/q).read_text()!=s:write(serial/q,s)
    st=(seed/h/'State.h').read_text().replace('#include "cell.h"\n#include "Observation.h"\n','')
    st=st[:st.index('  uint8_t left,')]+'''  uint8_t prediction,axis,hx,hy,mx,my,rev,bandL,bandA;
'''+st[st.index('};\nstruct View'):]
    st=st[:st.index('struct Memory')]+'''struct Memory{uint32_t tick=0;};
static_assert((-1 >> 1)==-1,"signed shift");
'''+st[st.index('struct State\n'):]
    st=st.replace('  std::array<uint8_t,80> geometry{};\n','')
    st=st[:st.index('  unsigned limited')]+'''  unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  void advance(unsigned,unsigned,unsigned,unsigned) { ++memory.tick; }
};
static_assert(sizeof(State)<=96,"H1 state");
}
'''
    storefile(h/'State.h',st)
    nd=(seed/h/'Node.h').read_text().replace('#include "E11Graph.h"\n','')
    nd=nd[:nd.index('inline unsigned residual(')]+nd[nd.index('inline unsigned spanOf('):nd.index('// One already available contact')]
    nd=nd[:nd.index('  fill=1+')] + '''  return scale;
}
inline void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
                      const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above){
  splitView(s,cs,part,canSpl,left,above);
  s.evidence={};
  if(left&&above){
    unsigned scratch=0;
    s.evidence.bandL=uint8_t(spanOf(*left,scratch));
    s.evidence.bandA=uint8_t(spanOf(*above,scratch));
  }
}
}
'''
    storefile(h/'Node.h',nd)
    a=f.read_text()
    a=re.sub(r'#if defined\(E11_MEASURE\).*?#endif\n','',a,flags=re.S)
    assert 'flat'not in a and 'surface'not in a
    storefile(h/'Aperture.h',a)
    engine=r'''#include "CommonDef.h"
#include "E11/Model.h"
namespace e11 {
const char revision[]="H1";
const unsigned modelId=MODEL;
}
#if JVET_BJUT_ATG_E11
#include "E11/State.h"
#include "E11/Aperture.h"
namespace e11 {
unsigned State::request(unsigned ctx,unsigned raw,const BinProbModel_Std&){
   if(!a.qp)return raw;
   const unsigned g=familyOf(ctx);
   int d=0;
   if(g==0||g==10){
      d=aperture::node<15>(g,ctx,a.inter,a.plane,evidence.axis,evidence.rev,a.lw+a.lh,
                            a.lw0+a.lh0,a.aw0+a.ah0,evidence.bandL+evidence.bandA);
   }else if(g==12||g==13){
      d=aperture::spectral<15>(g,a.x,a.y,spectra[0],spectra[1],spectra[3],spectra[2],a.kind,a.edge);
   }
   return d?unsigned(emit<2>(int(raw),d)):raw;
}
}
#endif
'''
    storefile(lib/'E11Engine.cpp',engine.replace('MODEL',hex(sig)))
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase='Phys',model=name,sps=sig,design='analytic',arrays=2*(13+49+3+504+4)),indent=1))
    write(R/tag/'order.txt','physical 15\n')
    path=R/tag/'streams'
    if not path.exists():path.symlink_to(R/'Phys/streams',target_is_directory=True)
    if not (R/'versions'/tag/'identity.json').is_file():
        with (R/'build-H1.log').open('w')as fp:subprocess.run(['make','-j'],cwd=serial,env=dict(clean(),HHI_JOBS='5'),stdout=fp,stderr=fp,check=True)
        inventory(tag,serial)
    validate(tag,True,workers=2)
    validate(tag,False,workers=2)
if __name__=='__main__':
    while not (R/'Phys/plan.json').exists():time.sleep(5)
    bake()
