from factory11 import *
import quant11
def install(tag='D1',base='B1'):
    if (R/'versions'/tag/'identity.json').exists():return
    t=R/'tariffs'/tag
    plan=json.loads((t/'ready.json').read_text())
    assert plan['sha']==sha(t/'E11Rates.h')
    assert plan['model']==roster(base)[1]
    lower(tag,'Orbit',plan['model'],'byte')
    h=common/'TypeDef.h'
    shell=(R/'versions'/base/'HHI'/h).read_text()
    p='#ifndef JVET_BJUT_ATG_E11\n'
    put(h,shell.replace(p,'''// Encoder-only pricing of alternative coefficient paths, no decoder state.
#ifndef JVET_BJUT_ATG_E11_RD
#define JVET_BJUT_ATG_E11_RD 1
#endif
#if JVET_BJUT_ATG_E11_RD < 0 || JVET_BJUT_ATG_E11_RD > 1
#error "E11_RD must be binary"
#endif
'''+p))
    q=R/'versions/Q2/HHI'
    def take(path):return (q/path).read_text()
    put(common/'E11Mode.h','''#pragma once
#include "E11/Mode.h"
namespace E11 {
inline int policy(){
  static const int v=e11::encoderMode()>0?JVET_BJUT_ATG_E11_RD:0;
  return v;
}
}
''')
    enc=P('source/Lib/EncoderLib')
    for s in [common/'E11Frontier.h',common/'DepQuant.cpp',enc/'IntraSearch.cpp',enc/'InterSearch.cpp']:put(s,take(s))
    put(enc/'E11Rates.h',(t/'E11Rates.h').read_text())
    key=enc/'CABACWriter.h'
    s=(R/'versions'/base/'HHI'/key).read_text()
    put(key,s.replace('  void setPathMode(unsigned mode)','''  void attachLocalEstimator(e11::State *p)
  {
    CHECK(isEncoding(), "Candidate projection is estimator-only");
    m_path = p;
  }
  void setPathMode(unsigned mode)''').replace('null for all RDO estimators','null outside emission and coefficient pricing'))
    h=enc/'E11Decision.h'
    st=take(h).replace('#include "CABACWriter.h"','#include "CABACWriter.h"\n#include "E11Rates.h"')
    quote='''struct Price : BitEstimator_Std, protected ProbModelTables {
   Terms state;
   void encodeBin(unsigned bin,unsigned ctx) override {
      auto& m=static_cast<CtxStore<BinProbModel_Std>&>(*this)[ctx];
      unsigned row=state.rate(ctx,m.state_est(),m);
      m_estFracBits+=m_binFracBits[row].intBits[bin];
      m.update(bin);
   }
};
struct Work {
   Price engine;'''
    st=st.replace('struct Work {\n   BitEstimator_Std engine;',quote)
    st=st.replace('    writer.resetBits();','''    writer.resetBits();
    worker.engine.state.initialize(tu);
    writer.attachLocalEstimator(&worker.engine.state);''')
    assert 'struct Price' in st
    put(h,st)
    path=P('source/App/EncoderApp/encmain.cpp')
    src=(R/'versions'/base/'HHI'/path).read_text()
    put(path,src.replace('  const int e11profile=',r'''  fprintf(stdout,"E11 DQ reprice compiled=%d\n",int(JVET_BJUT_ATG_E11_RD));
  const int e11profile='''))
    sync()
    build(tag)
if __name__=='__main__':
    for _ in range(1200):
        if (R/'versions/B5/identity.json').is_file():break
        time.sleep(2)
    assert (R/'versions/B5/identity.json').is_file()
    install(*sys.argv[1:])

