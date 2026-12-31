from emit8 import *
import re
def install():
    for line in (ref/'E9-SHA256SUMS').read_text().splitlines():
        h,loc=line.split('  ',1);assert sha(ref/loc)==h
    modes()
    generate_code()
    tag=(t/'tag6.inc').read_text()
    block=tag[tag.index('struct Map6'):tag.index('inline void queryLabels')]
    block=block.replace('  void init(const Picture&pic)','  template<class P> void init(const P&pic)')
    block=block.replace('  void store(const CodingUnit&cu){\n    const auto &q=cu.Y();\n    const uint8_t label=leafLabel(cu);','  template<class Rect> void store(const Rect&q,uint8_t label){')
    header='''#pragma once
#include "Atg85Config.h"
#if JVET_BJUT_ATG_E9
#include <vector>
#include <algorithm>
#include <cstdint>
namespace Atg9 {
'''+block+'} // namespace Atg9\n#endif\n'
    put(core+'Atg9Labels.h',header)
    edit(core+'Picture.h',[('#include "SEIFilmGrainSynthesizer.h"','#include "SEIFilmGrainSynthesizer.h"\n#include "Atg9Labels.h"'),('  uint32_t margin;','''  uint32_t margin;
#if JVET_BJUT_ATG_E9
  Atg9::Map6 labels9;
#endif''')])
    edit(core+'Picture.cpp',[('''                        APS *lmcsAps, APS *scalingListAps)
{''','''                        APS *lmcsAps, APS *scalingListAps)
{
#if JVET_BJUT_ATG_E9
  labels9.poc=-99999;
  labels9.cells.clear();
#endif''')])
    obs=tag[:tag.index('struct Map6')]+tag[tag.index('inline void queryLabels'):tag.index('inline thread_local')]
    obs+=tag[tag.index('inline void capture'):]
    obs=obs.replace('auto &m=store6[pic];','auto &m=pic->labels9;').replace('m.store(cu);','m.store(cu.Y(),leafLabel(cu));')
    obs=obs.replace('auto it=store6.find(p);','const auto &tmap=p->labels9;').replace('it!=store6.end()&&it->second.poc==p->m_poc','tmap.poc==p->m_poc && !tmap.cells.empty()').replace('queryLabels(it->second','queryLabels(tmap')
    assert 'store6'not in obs
    warp=(t/'warp5.inc').read_text()
    warp=warp[warp.index('  if (!other'):]
    warp=re.sub(r't\[(\d+)\]',lambda m:'t['+str(int(m[1])+(32 if int(m[1])>=74 else 0))+']',warp)
    edit(core+'Atg9Observe.h',[
        ('inline void sampleBase(',obs+'\ninline void sampleBase('),
        ('uint16_t *t,bool rich,bool relative)','uint16_t *t,bool rich,bool relative,bool transport)'),
        ('  std::fill_n(t,rich?74:25,uint16_t(0));','  std::fill_n(t,rich?74:25,uint16_t(0));'),
        ('    t[73]=log2p((xhi-xlo)+(yhi-ylo))+a0;\n  }','    t[73]=log2p((xhi-xlo)+(yhi-ylo))+a0;\n  }\n  if(!transport)return;\n'+warp),
        ('  sampleBase(cs,part,t,mode>=16,mode>=19);','''  if (mode>=21) std::fill_n(t+74,70,uint16_t(0));
  sampleBase(cs,part,t,mode>=16,mode>=19,mode>=21 && mode<=23);
  if (mode>=21) query6(cs,part,t);''')])
    for k,cond in [('EncoderLib/CABACWriter.cpp','m_path && m_path->mode>=21'),('DecoderLib/CABACReader.cpp','m_binDecoder.path.mode>=21')]:
        cmd='  coding_unit(cu, partitioner, cuCtx);'
        edit(lib+k,[(cmd,cmd+'\n#if JVET_BJUT_ATG_E9\n  if ('+cond+') Atg9::capture(cu);\n#endif')])
    inputs=[t/f for f in ['native8.py','emit8.py','tag6.inc','warp5.inc','scale3.hpp','union8run.cpp','land6.hpp','land5.hpp']]
    for cdir in ['taggedB','move8','union8','projection','scaleB']:
        inputs+=sorted((r/cdir).glob('*.fit'))
    spec=dict(implementation='S8',primary='joint',challenge='fused_hi',other=['fused','leaf'],development=['history','dev32','main','classB'],held=['unseen32','freshB'],version={'10':'joint','11':'fused','12':'fused_hi','13':'leaf'},hashes={str(f.relative_to(w)):sha(f)for f in inputs})
    q=r/'freeze8.json'
    if q.exists():assert spec==json.loads(q.read_text())
    else:q.write_text(json.dumps(spec,indent=2)+'\n')
if __name__=='__main__':install()
