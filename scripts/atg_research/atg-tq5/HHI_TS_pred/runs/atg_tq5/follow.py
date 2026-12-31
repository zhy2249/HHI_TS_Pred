from configure import *
import configure as cc
def latest(g,e,out):
 if not cc.files:generate()
 c='Lib/CommonLib/';d='Lib/DecoderLib/';r='Lib/EncoderLib/'
 f=c+'TypeDef.h';s=cc.files[f];s=s.replace('// 2: support-only ablation. Select W1 (2) or J3-Add (3) above.', '''// 2: F2 support-only control, 3: F3 in-loop feedback experiment.
// Select W1 (2) or J3-Add (3) above. All TQ5 profiles use new SPS IDs.''').replace('JVET_BJUT_TQ5 > 2','JVET_BJUT_TQ5 > 3').replace('TQ5_ENABLED && JVET_BJUT_TQ5 == 1','TQ5_ENABLED && JVET_BJUT_TQ5 != 2')
 cc.files[f]=s
 f=c+'AdaptiveLoopFilterEcm.cpp'
 s=cc.files[f];a=s.index('  pic.tq5Display.resize');b=s.index('  for (auto *tu : cs.tus)',a)
 cc.files[f]=s[:a]+'''#if JVET_BJUT_TQ5 == 3
  // All inputs of a TU are read before this same TU is overwritten.
  // The picture has finished all filtering and entropy processing.
  PelBuf out = base;
#else
'''+s[a:b]+'''#endif
'''+s[b:]
 f=d+'DecLib.cpp';cc.files[f]=cc.files[f].replace('cs.sps->m_alfImprovementsEnabledFlag && !m_targetSubPicIdx)','cs.sps->m_alfImprovementsEnabledFlag && !m_targetSubPicIdx && !m_pic->m_fieldPic)').replace('Preserve the clipped DPB surface and its SEI.','Only F3 updates the DPB and its SEI.')
 f=r+'EncGOP.cpp';s=cc.files[f];a=s.index('        // Retain the original reference plane');b=s.index('\n      }',a)
 cc.files[f]=s[:a]+'''#if JVET_BJUT_TQ5 != 3
'''+s[a:b]+'''
#endif'''+s[b:]
 f=c+'Picture.h';cc.files[f]=cc.files[f].replace('// Separate storage: no post-processed sample enters prediction, DPB or base hashes.','// F1/F2 separate display output from the DPB. F3 leaves tq5Display empty.')
 f='App/EncoderApp/encmain.cpp'
 k='  fprintf(stdout, "E10 Light group=%u model=%s\\n", e10::profile, e10::revision);'
 if f not in cc.files:after(f,k,'''#if TQ5_ENABLED
  fprintf(stdout, "TQ5 F%d identity=0x%04X reference_feedback=%d\\n",
          JVET_BJUT_TQ5, e10::code(e10::profile), int(JVET_BJUT_TQ5 == 3));
#endif''')
 cc.root=lambda a,b:out
 cc.setup(g,e)
if __name__=='__main__':
 latest(int(sys.argv[1]),int(sys.argv[2]),V/sys.argv[3])
