from bank7 import *
app=f/'publish'/'HHI';ctrl=f/'zero'/'HHI'
def prep(dst,mode):
 dst.mkdir(parents=True,exist_ok=True)
 for p in e_base.iterdir():
    if p.name in ['lib','build','bin']:continue
    if p.is_dir():shutil.copytree(p,dst/p.name,dirs_exist_ok=True)
    else:shutil.copy(p,dst/p.name)
 shutil.copy(oldroot.parent/'publish/HHI/Makefile' if (oldroot.parent/'publish/HHI/Makefile').exists() else here.parent/'atg_tq6/publish/HHI/Makefile',dst/'Makefile')
 s=dst/'source'
 def edit(path,v):
    p=s/path;r=(e_base/'source'/path).read_text()
    for x,y in v:
        assert r.count(x)==1,(path,x,r.count(x));r=r.replace(x,y)
    synced(p,r)
 def later(x,y):return (x,x+'\n'+y)
 edit('Lib/CommonLib/TypeDef.h',[later('#define CABAC_RETRAINED_INIT 1','''
// TQ7 N1: conditional inverse transform. Set to 0 for the retrained Current.
#define JVET_BJUT_TQ7 '''+str(mode)+'''
#if JVET_BJUT_TQ7 != 0 && JVET_BJUT_TQ7 != 1
#error TQ7 requires either 0 (Current) or 1 (N1).
#endif
#if JVET_BJUT_TQ7 && !CABAC_RETRAINED_INIT
#error TQ7 N1 was defined for the retrained baseline.
#endif
#if JVET_BJUT_TQ7
static constexpr unsigned TQ7_N1_ID = 0xD7A1;
#endif''')])
 for which in ['Encoder','Decoder']:
    edit(f'App/{which}App/{which[:3].lower()}main.cpp',[later(f'fprintf(stdout, "NextSoftware2: {which} Version %s ", NX2_VERSION);',r'''#if JVET_BJUT_TQ7
  fprintf(stdout, "[TQ7-N1=0x%04X] ", TQ7_N1_ID);
#else
  fprintf(stdout, "[TQ7=0] ");
#endif''')])
 a='  // Other SPS extension flags checked here.'
 ins='        switch (SPSExtensionFlagIndex(i))'
 edit('Lib/EncoderLib/VLCWriter.cpp',[later(a,'''#if JVET_BJUT_TQ7
  sps_extension_flags[7] = true;
#endif'''),(ins,'''#if JVET_BJUT_TQ7
        if (i == 7)
        {
          xWriteCode(TQ7_N1_ID, 16, "tq7_inverse_transform_id");
          continue;
        }
#endif
'''+ins)])
 edit('Lib/DecoderLib/VLCReader.cpp',[later('  xReadFlag(uiCode, "sps_extension_present_flag");','''#if JVET_BJUT_TQ7
  CHECK(!uiCode, "TQ7 N1 requires its private SPS identity");
#endif'''),('    bool bSkipTrailingExtensionBits = false;\n    for (int i = 0; i < NUM_SPS_EXTENSION_FLAGS;', '''#if JVET_BJUT_TQ7
    CHECK(!sps_extension_flags[7], "Missing TQ7 N1 identity");
#else
    CHECK(sps_extension_flags[7], "Private SPS extension 7 is disabled in TQ7 Current mode");
#endif
    bool bSkipTrailingExtensionBits = false;
    for (int i = 0; i < NUM_SPS_EXTENSION_FLAGS;'''),(ins,'''#if JVET_BJUT_TQ7
        if (i == 7)
        {
          CHECK(bSkipTrailingExtensionBits, "Unknown extension before TQ7 id");
          xReadCode(16, uiCode, "tq7_inverse_transform_id");
          CHECK(uiCode != TQ7_N1_ID, "Wrong TQ7 identity");
          continue;
        }
#endif
'''+ins)])
 edit('Lib/CommonLib/TrQuant.h',[('  void invTransformNxN(','''#if JVET_BJUT_TQ7
  void invTQ7(TransformUnit &tu, CompID comp, PelBuf &res, const QpParam &qp, bool ready,
              const CPelBuf &pred, const std::vector<Pel> *lut = nullptr);
#endif
  void invTransformNxN(''')])
 edit('Lib/CommonLib/TrQuant.cpp',[('void TrQuant::invTransformNxN(','''#if JVET_BJUT_TQ7
#include "TQ7Inverse.inl"
#endif

void TrQuant::invTransformNxN(''')])
 def hook(n,old,extra):
    r=' '*n+'m_pcTrQuant->invTransformNxN('+old+', hasSignPred);'
    v=' '*n+'m_pcTrQuant->invTQ7('+old+', hasSignPred, '+extra+');'
    return (r,'#if JVET_BJUT_TQ7\n'+v+'\n#else\n'+r+'\n#endif')
 edit('Lib/EncoderLib/IntraSearch.cpp',[hook(4,'tu, COMP_Y, res, qp','prd')])
 edit('Lib/EncoderLib/InterSearch.cpp',[hook(16,'tu, compID, resiBuf, cQP','csFull->getPredBuf(compArea),\n                                      lumaReshaping ? &m_pcReshape->m_fwdLUT : nullptr')])
 edit('Lib/DecoderLib/DecCu.cpp',[hook(4,'tu, compID, piResi, cQP','piPred'),hook(4,'currTU, compID, resiBuf, cQP','cs.getPredBuf(area),\n                        lumaReshape ? &m_pcReshape->m_fwdLUT : nullptr')])
 for name in ('TQ7Inverse.inl','TQ7Weights.inl'):
    if (f/name).exists():shutil.copy(f/name,s/'Lib/CommonLib'/name)
if __name__=='__main__':
 print(app,ctrl)
 if 'zero'in sys.argv:prep(ctrl,0)
 if 'pub'in sys.argv:prep(app,1)
