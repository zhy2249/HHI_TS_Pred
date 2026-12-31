from pathlib import Path
import os,shutil
N=Path(__file__).resolve().parents[1]; lib=N/'HHI/source/Lib'; n1=N.parent/'e10-n1'
src=(n1/'lab/prepare.py').read_text()
src=src[:src.index(" prepend('CommonLib/Picture.h'")]+src[src.index(" for side in ('Encoder'"):]
src=src.replace('N1','NX').replace('n1','nx').replace('const nx::Input &v','nx::Input &v').replace('0x6e00','0x7000').replace('0x6e20','0x7280')
src=src.replace('nx::predict(v,ctxId,raw)','nx::predict(v,ctxId,raw,probModel.getStateUsed().first,probModel.getStateUsed().second)')
i=src.index("  if not enc:u=u.replace")
src=src[:i]+'''  u=replace(u,'  probModel.update(bin);','  nx::finish(v,ctxId,raw,bin);\\\\n  probModel.update(bin);')
'''+src[src.index("  t=t[:end]",i):]
src=src.replace(' 0 = retrained Current. 1/2/4/8/16 = S/P/R/V/J. 32 = common control.', ' 0 = retrained Current. 100*task + subset. 32 = common control.')
src=src.replace('#define JVET_BJUT_ATG_NX 31','#define JVET_BJUT_ATG_NX 631')
src=src.replace('JVET_BJUT_ATG_NX < 0 || JVET_BJUT_ATG_NX > 32','JVET_BJUT_ATG_NX && ((JVET_BJUT_ATG_NX / 100 < 2) || (JVET_BJUT_ATG_NX / 100 > 6) || !(JVET_BJUT_ATG_NX % 100) || (JVET_BJUT_ATG_NX % 100 > 32) || (JVET_BJUT_ATG_NX / 100 < 4 && JVET_BJUT_ATG_NX % 100 > 15 && JVET_BJUT_ATG_NX % 100 != 32))')
src=src.replace('pcSPS->nxMode>32','pcSPS->nxMode>632')
src=src.replace('pcSPS->nxMode=uiCode-0x7000;','''pcSPS->nxMode=uiCode-0x7000;
          const auto taskId=pcSPS->nxMode/100, partId=pcSPS->nxMode%100;
          CHECK(taskId<2||taskId>6||!partId||(partId!=32&&partId>(taskId<4?15u:31u)),"Unknown NX profile");''')
src=src.replace('xReadFlag(uiCode, "sps_extension_present_flag");','xReadFlag(uiCode, "sps_extension_present_flag");')
src=src.replace("  p.write_text(s)\nif __name__",'''  if not enc:
   i=s.index('  xReadRbspTrailingBits();',s.index('  xReadFlag(uiCode, "sps_extension_present_flag");'))
   s=s[:i]+'#if defined(NX_CAPTURE) && JVET_BJUT_ATG_NX\\\\n  CHECK(pcSPS->nxMode, "Capture expects Current");\\\\n  pcSPS->nxMode=999;\\\\n#endif\\\\n'+s[i:]
  p.write_text(s)
if __name__''')
(N/'lab/prepare.py').write_text(src)
for k in ('N1Refs.inl','N1Odds.h'):shutil.copy(n1/'HHI/source/Lib/CommonLib'/k,lib/'CommonLib'/k.replace('N1','NX'))
for name in ['CABACReader','CABACWriter']:
 enc=name.endswith('Writer');p=lib/('EncoderLib'if enc else 'DecoderLib')/(name+'.h')
 s=p.read_text()
 i=s.index('class '+name+' ');i=s.index('{',i)+1
 s=s[:i]+'''
#if JVET_BJUT_ATG_NX
  nx::Input m_nx;
#endif
'''+s[i:]
 i=s.index('class '+name+' ');i=s.rfind('\n',0,i)
 s=s[:i]+'''
#if JVET_BJUT_ATG_NX
#include "CommonLib/NXInput.h"
#endif
'''+s[i:]
 p.write_text(s)
p=lib/'CommonLib/ContextModelling.h'
s=p.read_text()
s=s.replace('unsigned sigCtxIdAbs(int scanPos, const TCoeff *coeff, const int state)','''unsigned sigCtxIdAbs(int scanPos, const TCoeff *coeff, const int state
#if JVET_BJUT_ATG_NX
                       , uint8_t *nxPair=nullptr
#endif
                       )''',1)
s=s.replace('    m_tmplCpSum1 = sumAbs - numPos;', '''#if JVET_BJUT_ATG_NX
    if(nxPair){nxPair[0]=uint8_t(numPos);nxPair[1]=uint8_t(sumAbs);}
#endif
    m_tmplCpSum1 = sumAbs - numPos;''',1)
p.write_text(s)

