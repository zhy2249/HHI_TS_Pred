import zipfile
from base import *
def root(g,e=1):return V/('HHI' if (g,e)==(3,1)else f'hhi_{g}_{e}')
src=Z/'clean/HHI'
files={}
def add(f,tag,edit):
 t=files.get(f,(src/'source'/f).read_text())
 assert t.count(tag)==1,(f,tag,t.count(tag))
 files[f]=t.replace(tag,edit)
def after(f,tag,txt):add(f,tag,tag+'\n'+txt)
def generate():
 c='Lib/CommonLib/'
 e='Lib/EncoderLib/'
 d='Lib/DecoderLib/'
 f=c+'TypeDef.h'
 after(f,'#define JVET_BJUT_ATG_E10 3','''// TQ5 experimental output reconstruction. 0: unchanged, 1: F1,
// 2: support-only ablation. Select W1 (2) or J3-Add (3) above.
// Set the E10 group to 0 to restore retrained Current.
#define JVET_BJUT_TQ5 1
#if JVET_BJUT_TQ5 < 0 || JVET_BJUT_TQ5 > 2
#error "Invalid TQ5 profile"
#endif
#define TQ5_ENABLED (JVET_BJUT_ATG_E10 >= 2 && JVET_BJUT_TQ5)
#define TQ5_MARKS (TQ5_ENABLED && JVET_BJUT_TQ5 == 1)''')
 f=c+'CommonDef.h'
 k='inline unsigned code(unsigned m) { return m == profile ? e10weights::headerId(profile, modelFingerprint) : 0; }'
 add(f,k,'''#if TQ5_ENABLED
inline unsigned code(unsigned m)
{
  return m == profile ? (tuned() ? 0xD580u : 0xD500u) + 16 * JVET_BJUT_TQ5 + profile : 0;
}
#else
'''+k+'''
#endif''')
 f=c+'Picture.h'
 after(f,'struct Picture : public UnitArea\n{','''#if TQ5_ENABLED
  // Separate storage: no post-processed sample enters prediction, DPB or base hashes.
  std::vector<Pel> tq5Display;
#if TQ5_MARKS
  std::vector<uint16_t> tq5Bits;
  size_t tq5Word(unsigned x, unsigned y) const
  {
    return size_t(y >> 2) * ((lwidth() + 3) >> 2) + (x >> 2);
  }
  static uint16_t tq5Bit(unsigned x, unsigned y) { return uint16_t(1u << (4 * (y & 3) + (x & 3))); }
  void tq5Flag(unsigned x, unsigned y) { tq5Bits[tq5Word(x,y)] |= tq5Bit(x,y); }
  bool tq5Marked(unsigned x, unsigned y) const { return (tq5Bits[tq5Word(x,y)] & tq5Bit(x,y)) != 0; }
#endif
  void tq5Reset(bool enabled)
  {
    tq5Display.clear();
#if TQ5_MARKS
    tq5Bits.assign(enabled ? size_t((lwidth() + 3) >> 2) * ((lheight() + 3) >> 2) : 0, 0);
#else
    (void)enabled;
#endif
  }
  PelUnitBuf tq5Output()
  {
    PelUnitBuf yuv = getRecoBuf();
    if (!tq5Display.empty()) yuv.Y() = PelBuf(tq5Display.data(), yuv.Y().width, yuv.Y().height);
    return yuv;
  }
#endif''')
 for read in (True,False):
    lib=d if read else e;who='CABACReader'if read else'CABACWriter'
    f=lib+who+'.h';anchor='  BinDecoderBase &m_binDecoder;'if read else'  BinEncIf        &m_binEncoder;'
    after(f,anchor,'''#if TQ5_MARKS
  Picture *m_tq5Pic = nullptr;
  unsigned m_tq5X = 0, m_tq5Y = 0;
#endif''')
    f=lib+who+'.cpp'
    t=(src/'source'/f).read_text()
    a=t.index('void '+who+'::residual_coding_coef(')
    b=t.index('void '+who+'::residual_coding_subblock(')
    j=t.index('  cctx.setScanPosLast(tu.lastPos[compID]);',a)
    path='m_binDecoder.path.' if read else 'm_path->'
    cond='m_binDecoder.path.mode' if read else 'm_path'
    t=t[:j]+'''#if TQ5_MARKS
  m_tq5Pic = nullptr;
  if ('''+cond+''' && compID == COMP_Y)
  {
    const auto &block = tu.blocks[COMP_Y];
    if (block.width >= 4 && block.height >= 4 && block.width <= 32 && block.height <= 32 &&
        !tu.cs->picture->tq5Bits.empty())
    {
      m_tq5Pic = tu.cs->picture;
      m_tq5X = block.x;
      m_tq5Y = block.y;
    }
  }
#endif
'''+t[j:]
    k='      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);'if read else'      m_binEncoder.encodeBin(sigFlag, sigCtxId);'
    i=t.index(k,t.index('void '+who+'::residual_coding_subblock('))+len(k)
    t=t[:i]+'''
#if TQ5_MARKS
      // advance() has just stored the original pre-update CABAC row.
      // No entropy estimate or feature lookup is repeated here.
      if (!sigFlag && m_tq5Pic && '''+path+'''memory.last >= 128)
      {
        m_tq5Pic->tq5Flag(m_tq5X + cctx.posX(nextSigPos), m_tq5Y + cctx.posY(nextSigPos));
      }
#endif'''+t[i:]
    files[f]=t
 f=c+'TrQuant.h'
 k='  void invTransformNxN(TransformUnit &tu, const CompID &compID, PelBuf &pResi, const QpParam &cQPs,'
 add(f,k,'''#if TQ5_ENABLED
  void tq5Project(TransformUnit &tu, const CPelBuf &before, const CPelBuf &finalY, PelBuf display);
#endif
'''+k)
 f=c+'TrQuant.cpp'
 files[f]=(src/'source'/f).read_text()+'''
#if TQ5_ENABLED
// The caller owns the base picture. Only the independent output buffer is written.
void TrQuant::tq5Project(TransformUnit &tu, const CPelBuf &before, const CPelBuf &finalY, PelBuf display)
{
  const auto &b = tu.blocks[COMP_Y];
  const auto &s = *tu.cu->slice;
  if (!b.valid() || b.width < 4 || b.height < 4 || b.width > 32 || b.height > 32 ||
      !TU::getCbf(tu, COMP_Y) || tu.lastPos[COMP_Y] < 0 || !TU::getDelayedSignCoding(tu, COMP_Y) ||
      s.m_depQuantEnabledIdc != 1 || s.m_explicitScalingListUsed || s.m_signDataHidingEnabledFlag ||
      s.m_sps->m_bitDepths[ChannelType::LUMA] != 10)
  {
    return;
  }
  const int width = int(b.width), height = int(b.height);
  Pel samples[32 * 32];
  PelBuf diff(samples, b);
  bool changed = false;
  for (int y = 0; y < height; ++y)
    for (int x = 0; x < width; ++x)
    {
      const int v = int(before.at(b.x+x,b.y+y)) - finalY.at(b.x+x,b.y+y);
      diff.at(x,y) = Pel(v);
      changed |= v != 0;
    }
  if (!changed) return;
  // Same forward basis as preCalcTrans, without staging alternative transform candidates.
  CoeffBuf spectrum(m_tempCoeff, b);
  spectrum.fill(0);
  xT(tu, COMP_Y, diff, spectrum, width, height);
  const bool secondary = TU::getNstIdx(tu, COMP_Y) && !TU::isNSPTAllowed(width,height);
  if (secondary) xFwdLfnst(tu, COMP_Y, m_tempCoeff);
  const auto q = tu.getCoeffs(COMP_Y);
  for (int y = 0; y < height; ++y)
    for (int x = 0; x < width; ++x)
    {
      int w = q.at(x,y) != 0 ? 2 : -1;
#if TQ5_MARKS
      if (w < 0 && tu.cs->picture->tq5Marked(b.x+x,b.y+y)) w = 1;
#endif
      auto &v = spectrum.at(x,y);
      v = TCoeff(std::clamp<int64_t>(int64_t(w) * v, -32767, 32767));
    }
  if (secondary) xInvLfnst(tu, COMP_Y);
  xIT(tu, COMP_Y, spectrum, diff);
  for (int y = 0; y < height; ++y)
    for (int x = 0; x < width; ++x)
    {
      const int v = diff.at(x,y);
      const int a = (std::abs(v) + 4) >> 3;
      display.at(b.x+x,b.y+y) = Pel(std::clamp(int(finalY.at(b.x+x,b.y+y)) + (v < 0 ? -a : a),0,1023));
    }
}
#endif
'''
 f=c+'AdaptiveLoopFilterEcm.h'
 after(f,'  void copyAddInputsBeforeDBF(const CodingStructure &cs, TrQuant &trQuant);','''#if TQ5_ENABLED
  void tq5Reconstruct(CodingStructure &cs, TrQuant &trQuant);
#endif''')
 f=c+'AdaptiveLoopFilterEcm.cpp'
 files[f]=(src/'source'/f).read_text()+'''
#if TQ5_ENABLED
void AdaptiveLoopFilterEcm::tq5Reconstruct(CodingStructure &cs, TrQuant &trQuant)
{
  auto &pic = *cs.picture;
  const auto base = pic.getRecoBuf(COMP_Y);
  const auto before = m_tempBufBeforeDb.getBuf(COMP_Y);
  pic.tq5Display.resize(size_t(base.width) * base.height);
  PelBuf out(pic.tq5Display.data(), base.width, base.height);
  out.copyFrom(base);
  for (auto *tu : cs.tus)
  {
    if (tu->blocks[COMP_Y].valid()) trQuant.tq5Project(*tu, before, base, out);
  }
#if TQ5_MARKS
  pic.tq5Bits.clear();
#endif
}
#endif
'''
 f=d+'DecLib.cpp'
 after(f,'  m_pic->m_poc                                  = pcSlice->m_poc;','''#if TQ5_ENABLED
  if (m_uiSliceSegmentIdx == 0)
    m_pic->tq5Reset(pcSlice->m_sps->m_e10Mode != 0 && pcSlice->m_sps->m_alfEnabledFlag &&
                    pcSlice->m_sps->m_alfImprovementsEnabledFlag);
#endif''')
 k='  m_prevPicPOC   = pcSlice->m_poc;'
 after(f,k,"""#if TQ5_ENABLED
  // finishPicture follows the normative adaptive luma clip and precedes
  // coefficient release. Preserve the clipped DPB surface and its SEI.
  if (cs.sps->m_e10Mode && cs.sps->m_alfEnabledFlag && cs.sps->m_alfImprovementsEnabledFlag && !m_targetSubPicIdx)
  {
    pcSlice->startProcessingTimer();
    m_alfEcm->tq5Reconstruct(cs, m_cTrQuant);
    pcSlice->stopProcessingTimer();
  }
#endif""")
 f=e+'EncGOP.cpp'
 k='    xGetBuffer(rcListPic, rcListPicYuvRecOut, numPicRcvd, timeOffset, pic, pocCurr, isField);'
 after(f,k,'''#if TQ5_ENABLED
    pic->tq5Reset(false);
#endif''')
 after(f,'        m_alfEcm->copyAddInputsBeforeDBF(cs, m_pcEncLib->m_cTrQuant);','''#if TQ5_ENABLED
        pic->tq5Reset(cs.sps->m_e10Mode != 0);
#endif''')
 k='      //-- For time output for each slice'
 add(f,k,'''#if TQ5_ENABLED
      if (pic->m_cs->sps->m_e10Mode && pic->m_cs->sps->m_alfEnabledFlag &&
          pic->m_cs->sps->m_alfImprovementsEnabledFlag && !isField)
      {
        m_alfEcm->tq5Reconstruct(*pic->m_cs, m_pcEncLib->m_cTrQuant);
        // Retain the original reference plane for subsequent prediction and SEI checks.
        for (PelUnitBuf *out : rcListPicYuvRecOut)
          if (out && !out->bufs.empty() && out->Y().buf == pic->getRecoBuf(COMP_Y).buf) *out = pic->tq5Output();
      }
#endif
'''+k)
 k='  xCalculateAddPSNR(pic, pic->getRecoBuf(), accessUnit, (double)dEncTime, snr_conversion, printFrameMSE, printMSSSIM,'
 add(f,k,'#if TQ5_ENABLED\n'+k.replace('pic->getRecoBuf()', 'pic->tq5Output()')+'\n#else\n'+k+'\n#endif')
 f='App/DecoderApp/DecApp.cpp'
 t=(src/'source'/f).read_text()
 for name in ['writeUpscaledPicture','write']:
    key='m_cVideoIOYuvReconFile[pic->m_layerId].'+name+'('
    assert t.count(key)==2
    start=0
    for _ in range(2):
        i=t.index(key,start);j=t.index(');',i)+2
        part=t[i:j]
        assert 'pic->getRecoBuf()' in part
        sub=part.replace('pic->getRecoBuf()','pic->tq5Output()')
        t=t[:i]+sub+t[j:];start=i+len(sub)
 files[f]=t
 # Keep the same convenient call site in builds without TQ5.
 f=c+'Picture.h'
 add(f,'    return yuv;\n  }\n#endif\n  uint32_t margin;', '''    return yuv;
  }
#else
  PelUnitBuf tq5Output() { return getRecoBuf(); }
#endif
  uint32_t margin;''')
def setup(g,e=1):
 if not files:generate()
 folder=root(g,e)
 with zipfile.ZipFile(W.parent/'CabacModelTraining-Z1-HHI.zip')as z:
    for n in z.namelist():
        f=n[4:];sub=f[7:]if f.startswith('source/')else''
        b=files[sub].encode()if sub in files else z.read(n)
        if sub=='Lib/CommonLib/TypeDef.h':
            b=b.replace(b'#define JVET_BJUT_ATG_E10 3',b'#define JVET_BJUT_ATG_E10 %d'%g).replace(b'#define JVET_BJUT_TQ5 1',b'#define JVET_BJUT_TQ5 %d'%e)
        synced(folder/f,b)
 print(g,e,len(files),flush=True)
if __name__=='__main__':
 for token in sys.argv[1:]:setup(*(int(x)for x in token))
