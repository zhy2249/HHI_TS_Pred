from prepare7 import *
L2=f/'c2'/'HHI'
def assemble():
 L2.mkdir(parents=True,exist_ok=True)
 for p in e_base.iterdir():
    if p.name in ['build','bin','lib']:continue
    if p.is_dir():shutil.copytree(p,L2/p.name,dirs_exist_ok=True)
    else:shutil.copy(p,L2/p.name)
 shutil.copy(app/'Makefile',L2/'Makefile')
 for fn in ['Lib/CommonLib/TypeDef.h','App/EncoderApp/encmain.cpp','App/DecoderApp/decmain.cpp','Lib/EncoderLib/VLCWriter.cpp','Lib/DecoderLib/VLCReader.cpp']:
    src=(app/'source'/fn).read_text().replace('TQ7-N1','TQ7-C2').replace('TQ7 N1','TQ7 C2').replace('TQ7_N1_ID','TQ7_C2_ID').replace('0xD7A1','0xD7A2').replace('JVET_BJUT_TQ7 1','JVET_BJUT_TQ7 2').replace('JVET_BJUT_TQ7 != 1','JVET_BJUT_TQ7 != 2').replace('1 (N1)','2 (C2)').replace('conditional inverse transform','phase- and occupancy-conditioned dequantization')
    synced(L2/'source'/fn,src)
 fn='source/Lib/CommonLib/DepQuant.cpp'
 src=(e_base/fn).read_text()
 tab=np.load('banks.npz')['ISAG_67'].reshape(-1,8)[::2]
 shift=np.array([63,31,21,15,12,10,9,7])
 lines=['  { '+', '.join(map(str,x))+' },'for x in tab+shift]
 assert np.all(abs(tab+shift)<128)
 x=src.index('void Quantizer::dequantBlock(')
 src=src[:x]+'''#if JVET_BJUT_TQ7
// C2. Low bit of the four-state machine determines the DQ lattice.
// Its complementary bit, the first three scan positions and the
// immediately preceding support bit select the reconstruction phase.
// The eight entries in each row replace weights for DQ indices 1..8.
static constexpr int8_t c2Phase[8][8] = {
'''+ '\n'.join(lines)+'''
};
#endif

'''+src[x:]
 x=src.index('    //----- dequant coefficients -----',x)
 src=src[:x]+'''#if JVET_BJUT_TQ7
  const bool useC2 = compID == COMP_Y && !enableScalingLists && channelBitDepth == 10 &&
                     tu.cs->slice->m_depQuantEnabledIdc == 1 && CU::isInter(*tu.cu) &&
                     !tu.cs->slice->m_explicitScalingListUsed && !tu.cs->slice->m_signDataHidingEnabledFlag &&
                     area.width >= 4 && area.width <= 32 && area.height >= 4 && area.height <= 32 &&
                     tu.mtsIdx[compID] != MtsType::SKIP && TU::getDelayedSignCoding(tu, compID);
  int previous = lastScanIdx + 2;
#endif
'''+src[x:]
 orig='''        const int     coefShift  = coeffShiftArray[qAbs];'''
 src=src.replace(orig,'''#if JVET_BJUT_TQ7
        const unsigned cell = unsigned(state >> 1) | (unsigned(scanIdx < 3) << 1)
                              | (unsigned(previous == scanIdx + 1) << 2);
        const int coefShift = useC2 && qAbs <= 8 ? c2Phase[cell][qAbs - 1] : coeffShiftArray[qAbs];
#else
'''+orig+'''
#endif''')
 old='      tCoeff[rasterPos] = (TCoeff)Clip3<int64_t>(minTCoeff, maxTCoeff, qSgn * nomTCoeff);'
 assert src.count(old)==1
 src=src.replace(old,old+'''
#if JVET_BJUT_TQ7
      previous = scanIdx;
#endif''')
 synced(L2/fn,src)
if __name__=='__main__':assemble()
