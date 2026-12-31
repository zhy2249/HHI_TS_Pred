from follow import *
def package(g,e,folder):
 latest(g,e,folder)
 def change(name,old,new):
    f=folder/'source'/name
    s=f.read_text();assert s.count(old)==1,(name,old)
    synced(f,s.replace(old,new))
 change('Lib/CommonLib/TypeDef.h','// 2: F2 support-only control, 3: F3 in-loop feedback experiment.', '''// 2: F2 support-only control, 3: F3 in-loop feedback experiment,
// 4: F4 only apply F1 to pictures starting with an I slice.''')
 change('Lib/CommonLib/TypeDef.h','JVET_BJUT_TQ5 > 3','JVET_BJUT_TQ5 > 4')
 change('Lib/CommonLib/TypeDef.h','#define TQ5_MARKS (TQ5_ENABLED && JVET_BJUT_TQ5 != 2)','#define TQ5_MARKS (TQ5_ENABLED && JVET_BJUT_TQ5 != 2)')
 change('Lib/DecoderLib/DecLib.cpp','m_pic->tq5Reset(pcSlice->m_sps->m_e10Mode != 0 && pcSlice->m_sps->m_alfEnabledFlag &&','''m_pic->tq5Reset((JVET_BJUT_TQ5 != 4 || pcSlice->isIntra()) &&
                    pcSlice->m_sps->m_e10Mode != 0 && pcSlice->m_sps->m_alfEnabledFlag &&''')
 change('Lib/DecoderLib/DecLib.cpp','&& !m_targetSubPicIdx && !m_pic->m_fieldPic)','''&&
      !m_targetSubPicIdx && !m_pic->m_fieldPic && (JVET_BJUT_TQ5 != 4 || m_pic->m_slices[0]->isIntra()))''')
 change('Lib/EncoderLib/EncGOP.cpp','pic->tq5Reset(cs.sps->m_e10Mode != 0);','pic->tq5Reset(cs.sps->m_e10Mode != 0 && (JVET_BJUT_TQ5 != 4 || pic->m_slices[0]->isIntra()));')
 change('Lib/EncoderLib/EncGOP.cpp','pic->m_cs->sps->m_alfImprovementsEnabledFlag && !isField)','''pic->m_cs->sps->m_alfImprovementsEnabledFlag && !isField &&
          (JVET_BJUT_TQ5 != 4 || pic->m_slices[0]->isIntra()))''')
 if e==1:
    assert (folder/'source/Lib/CommonLib/TypeDef.h').read_text().count('#define JVET_BJUT_TQ5 1')==1
if __name__=='__main__':package(int(sys.argv[1]),int(sys.argv[2]),V/sys.argv[3])
