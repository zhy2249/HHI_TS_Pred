"""Create the E10 instrumentation boundary. No E9 trained predictor code is linked."""
from hub import *
C=W/'source/Lib/CommonLib';U=C/'E10'
prev=S17/'HHI'
def body(rel):
    return subprocess.check_output(['git','show','266ce7b:'+str(rel)],cwd=W,text=True)
def onetime(s,x,y,n=1):
    assert s.count(x)==n,(x[:80],s.count(x))
    return s.replace(x,y)
def put(rel,s):
    path=W/rel
    if path.is_file() and path.read_text()==s:return
    if path.is_file()and not str(rel).startswith('source/Lib/CommonLib/E10/'):
        assert path.read_text()==body(rel),rel
    write(path,s)
def prior(rel):return (prev/rel).read_text()
def common(p):return prior('source/Lib/CommonLib/'+p)
def active(s):
    s=re.sub('JVET_BJUT_ATG_E(81|82|83|84|85|9)\\b','JVET_BJUT_ATG_E10',s)
    s=s.replace('m_atgPathMode','m_e10Mode').replace('atg_path_identity','e10_identity')
    s=s.replace('AtgPath::','e10::').replace('Atg9::','e10::').replace('Atg83::','e10::')
    s=s.replace('AtgPath','e10').replace('Atg83','e10').replace('Atg9','e10')
    return s
def makeobservers():
    word=common('AtgPath.h')
    view=word[word.index('struct View'):word.index('struct State')]
    event=common('Atg83Evidence.h');event=event[event.index('struct Evidence'):event.index('static_assert')]
    s='''#pragma once
#include "Mode.h"
#include "Evidence.h"
namespace e10 {
'''+event+view+'''struct State
{
  unsigned mode=0;
  uint16_t node=0,tu=0;
  View a{};
  Evidence evidence{};
  uint16_t spectra[4]{};
  uint16_t texture9[144]{};
  Memory memory{};
  Region region{};
  unsigned prev=~0u;
  void start() {const unsigned id=mode;*this=State{};mode=id;}
  void enterTU(unsigned depth) {
    a.clearCoeff(); a.tu=++tu; a.td=uint16_t(depth);
    a.phase=6; a.mask=a.ypos=a.bpos=a.rpos=a.plane=0;
  }
  unsigned predict(const Point&);
  template<class Prob> unsigned request(unsigned c,const Prob& m) {
    if(prev!=a.node){sample(region,*this);prev=a.node;}
    return predict(point(*this,c,m));
  }
  void advance(unsigned c,unsigned r,unsigned y) {
    if(uses(mode,H|A))memory.observe(c,r,y);
  }
};
} // namespace e10
'''
    write(U/'State.h',s)
    z=common('Atg9Labels.h')
    z=active(z.replace('#include "Atg85Config.h"','#include "CommonLib/CommonDef.h"'))
    write(U/'Labels.h',z)
    geometry=common('AtgPathGeometry.h')
    geometry=geometry[geometry.index('inline void splitView'):geometry.rindex('} // namespace')]
    geometry=geometry.replace('AtgPath::bucket','e10::bits')
    sp=common('Atg83Observe.h')
    sp=sp[sp.index('inline unsigned typeOf'):sp.index('inline void predict')]
    sp=sp.replace('void open(','void readNeighbours(')
    tmp=common('Atg9Observe.h')
    tmp=tmp[tmp.index('// One byte'):tmp.index('// A source-restricted')]
    tmp=tmp.replace('if (!p->m_cs || !p->m_cs->slice || !isLuma(part.chType))return;', 'if(!transport || !p->m_cs || !p->m_cs->slice || !isLuma(part.chType))return;')
    tmp=tmp.replace('labels9','e10Labels')
    s='''#pragma once
#include "State.h"
#include "CommonLib/Picture.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
namespace e10 {
'''+geometry+sp+tmp+'''
inline void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
                      const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above)
{
  splitView(s,cs,part,canSpl,left,above);
  if (uses(s.mode,S|F|P))readNeighbours(s.evidence,left,above,cs,part);
  if (!uses(s.mode,V|R|M)) return;
  auto*t=s.texture9;
  std::fill_n(t,144,uint16_t(0));
  if (uses(s.mode,V|M))sampleBase(cs,part,t,true,true,uses(s.mode,M));
  if (uses(s.mode,R))query6(cs,part,t);
  if (uses(s.mode,V|M))projectScale(t);
}
} // namespace e10
'''
    s=active(s)
    write(U/'Node.h',s)
def patch_operators():
    for rel in ['source/Lib/EncoderLib/CABACWriter.cpp','source/Lib/DecoderLib/CABACReader.cpp']:
        s=prior(rel);enc='Writer' in rel
        i=s.index('#if JVET_BJUT_ATG_E81\n#include "CommonLib/AtgPathGeometry.h"');j=s.index('#endif\n#endif',i)+len('#endif\n#endif')
        s=s[:i]+'''#if JVET_BJUT_ATG_E10
#include "CommonLib/E10/Node.h"
#endif'''+s[j:]
        i=s.index('    AtgPath::splitView(');j=s.index('#endif\n#endif\n  }\n#endif',i)+len('#endif\n#endif')
        pre=s[i:s.index(';',i)+1].replace('AtgPath::splitView','e10::enterNode')
        s=s[:i]+pre+s[j:]
        s=s.replace('m_binDecoder.path.mode >= 2','m_binDecoder.path.mode != 0')
        s=s.replace('if (p.mode >= 5) p.evidence={};','p.evidence={};')
        s=s.replace('if (m_binDecoder.path.mode>=21) Atg9::capture(cu);','if (e10::uses(m_binDecoder.path.mode,e10::R)) e10::capture(cu);')
        s=s.replace('if (m_path && m_path->mode>=21) Atg9::capture(cu);','if (m_path && e10::uses(m_path->mode,e10::R)) e10::capture(cu);')
        i=s.index('#if JVET_BJUT_ATG_E83\n#if JVET_BJUT_ATG_E85\n    if (p.mode >= 7)')
        j=s.index("    a.merge =",i)-1
        s=s[:i]+'    p.evidence.prediction=e10::typeOf(cu);'+s[j:]
        s=s.replace('m_path->mode >= 5','e10::uses(m_path->mode,e10::K)').replace('m_binDecoder.path.mode >= 5','e10::uses(m_binDecoder.path.mode,e10::K)')
        s=re.sub(r'if \(sp13 && sp13->mode>=33.*','if (sp13 && e10::uses(sp13->mode,e10::K))',s)
        s=s.replace('ep83','cursor10').replace('sp13','coeff10').replace('spectral13','spectral10')
        s=active(s).replace('#if JVET_BJUT_ATG_E10\n    p.evidence={};\n#endif','    p.evidence={};')
        assert 'Atg' not in s and 'path83' not in s
        put(rel,s)
    rel='source/Lib/EncoderLib/CABACWriter.h'
    put(rel,active(prior(rel)).replace('mode >= 2 ? &coder.path','mode ? &coder.path').replace('ATG only','E10 only'))
    rel='source/Lib/CommonLib/ContextModelling.h'
    put(rel,active(prior(rel).replace('#include "Atg85Config.h"\n','')))
    for name in ['Picture.cpp','Picture.h','SequenceParameterSet.h']:
        rel='source/Lib/CommonLib/'+name
        s=prior(rel).replace('Atg9Labels.h','E10/Labels.h').replace('labels9','e10Labels')
        put(rel,active(s))
    for name in ['EncLib.cpp','EncSlice.cpp','VLCWriter.cpp']:
        rel='source/Lib/EncoderLib/'+name
        s=active(prior(rel).replace('AtgPathConfig.h','E10/Mode.h'))
        s=s.replace('HHI_ATG_E81','HHI_ATG_E10').replace('E8.1 fixed','E10 fixed').replace('invalid ATG path model','invalid E10 model')
        put(rel,s)
    rel='source/Lib/DecoderLib/VLCReader.cpp'
    s=prior(rel).replace('Atg84Control.h','E10/Mode.h')
    i=s.index('  msg(INFO, "ATG E8.1 SPS mode=')
    j=s.index('#endif\n#endif\n}',i)
    s=s[:i]+'''  msg(INFO, "E10 decoder revision=%s profile=%u\\n",e10::revision,pcSPS->m_e10Mode);
'''+s[j+len('#endif\n'):]
    s=s.replace('requires E8.1 support','requires E10 support').replace('unknown ATG path model','unknown E10 model')
    put(rel,active(s))
def patch_bins():
    for part in ['Encoder','Decoder']:
        rel='source/Lib/'+part+'Lib/Bin'+part
        s=body(rel+'.h')
        key='#include "CommonLib/Contexts.h"'
        s=onetime(s,key,key+'\n#if JVET_BJUT_ATG_E10\n#include "CommonLib/E10/State.h"\n#endif')
        key='  void init('+('Output' if part=='Encoder' else 'Input')+'Bitstream *bitstream);'
        idx=s.index(key,s.index('class Bin'+part+'Base :'))
        s=s[:idx]+'''#if JVET_BJUT_ATG_E10
  e10::State path;
  void setPathMode(unsigned mode)
  {
    CHECK(mode > e10::limit || (mode && Ctx::NumberOfContexts != 1362), "Incompatible E10 context count");
    path.mode=mode; path.start();
  }
#endif
'''+s[idx:]
        put(rel+'.h',s)
        s=body(rel+'.cpp')
        key='void Bin'+part+'Base::start()\n{'
        s=onetime(s,key,key+'\n#if JVET_BJUT_ATG_E10\n  path.start();\n#endif')
        key='  uint32_t      lpsRange  = probModel.getLPS(m_range);'
        if part=='Decoder':
            s=s.replace('  unsigned      bin       = probModel.mps();\n','')
        s=onetime(s,key,'''  const unsigned raw=probModel.state_est();
#if JVET_BJUT_ATG_E10
  const unsigned row=path.mode ? path.request(ctxId,probModel) : raw;
  uint32_t lpsRange=path.mode ? (1+((m_range*std::min(row,511u-row))>>9)) : probModel.getLPS(m_range);
#else
  const unsigned row=raw;
  uint32_t lpsRange=probModel.getLPS(m_range);
#endif
  const unsigned majority=row>>8;
'''+('  unsigned bin=majority;\n' if part=='Decoder' else ''))
        s=s.replace('bin != probModel.mps()','bin != majority').replace('bin == probModel.mps()','bin == majority')
        s=onetime(s,'  probModel.update(bin);','''#if JVET_BJUT_ATG_E10
  if(path.mode)path.advance(ctxId,raw,bin);
#endif
  probModel.update(bin);''')
        put(rel+'.cpp',s)
    rel='source/App/EncoderApp/encmain.cpp'
    s=body(rel)
    s=onetime(s,'#include "CommonLib/TsFixedPrediction.h"','#include "CommonLib/TsFixedPrediction.h"\n#include "CommonLib/E10/Mode.h"')
    s=onetime(s,'  TsFixedPrediction::announce();',r'''  TsFixedPrediction::announce();
  const int e10profile=e10::encoderMode();
  fprintf(stdout,"E10 encoder compiled=%d revision=%s profile=%d\n",int(JVET_BJUT_ATG_E10),e10::revision,e10profile);
  if(e10profile<0){
    fprintf(stderr,"Unsupported or conflicting HHI_ATG_E10 setting.\n");
    return 2;
  }''')
    put(rel,s)
def implement():
    put('Makefile',prior('Makefile'))
    s=body('source/Lib/CommonLib/TypeDef.h')
    s=onetime(s,'#define CABAC_RETRAINED_INIT 1','''#define CABAC_RETRAINED_INIT 1

// E10. Zero disables E10 syntax and prediction. A nonzero value is the default profile.
// HHI_ATG_E10 overrides the encoder. The decoder reads the 16-bit SPS extension.
// A0 diagnostic profiles: 1..3 calibration, 4 history, 5 path, 6 geometry, 7 band,
// 8 pixels, 9 reference labels, 10 motion, 11 adaptation, 12 coefficients, 13..18 joint fits.
#ifndef JVET_BJUT_ATG_E10
#define JVET_BJUT_ATG_E10 17
#endif
#if JVET_BJUT_ATG_E10 < 0 || JVET_BJUT_ATG_E10 > 18 || (JVET_BJUT_ATG_E10 && !CABAC_RETRAINED_INIT)
#error "E10 needs a supported profile with the original retrained contexts"
#endif''')
    put('source/Lib/CommonLib/TypeDef.h',s)
    makeobservers()
    patch_operators();patch_bins()
if __name__=='__main__':implement()
