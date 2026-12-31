#if JVET_BJUT_TQ6
namespace
{
// Query the terminal index already used by the coefficient and dequantization paths.
// Only the first 13 positions in the first 4x4 diagonal group can change the mask.
struct SirWindow
{
  static constexpr uint16_t prefixes[14] = {
    0, 1, 17, 19, 275, 307, 311, 4407, 4919, 4983, 4991, 13183, 14207, 14335
  };
  const unsigned end;
  explicit SirWindow(int last) : end(unsigned(std::min(last, 13))) {}
  bool sparse() const { return end < 4; }
  uint16_t mask() const { return prefixes[end]; }
};

int64_t sirRound(int64_t v, unsigned shift)
{
  if (!shift) return v;
  const int64_t a = (std::abs(v) + (int64_t(1) << (shift-1))) >> shift;
  return v < 0 ? -a : a;
}

// Round the centered energy to a dyadic denominator. No floating point or
// per-sample division. All products use signed 64-bit intermediates.
unsigned sirExponent(int64_t h)
{
  const auto hi = uint32_t(uint64_t(h) >> 32);
  const unsigned l = hi ? 32u + floorLog2(hi) : unsigned(floorLog2(uint32_t(h)));
  return l + (2*h >= (int64_t(3) << l));
}

void sirRankTwo(const CPelBuf &guide, const CPelBuf &before, PelBuf finalY)
{
  const unsigned w = finalY.width, h = finalY.height;
  const unsigned shift = floorLog2(w) + floorLog2(h);
  const int64_t n = int64_t(w) * h;
  int64_t sumD = 0, sumR = 0, sumRR = 0, sumRD = 0;
  for (unsigned y=0; y<h; ++y)
  {
    for (unsigned x=0; x<w; ++x)
    {
      const int64_t d = int(before.at(x,y)) - finalY.at(x,y);
      const int64_t r = guide.at(x,y);
      sumD += d;
      sumR += r;
      sumRR += r*r;
      sumRD += r*d;
    }
  }
  const int64_t H = n*sumRR - sumR*sumR;
  const int64_t G = n*sumRD - sumR*sumD;
  const int64_t slope = H ? std::clamp<int64_t>(sirRound(256*G, sirExponent(H)), -512, 512) : 0;
  const int64_t intercept = 256*sumD - slope*sumR;
  const int64_t mult = n*slope;
  if (!mult && std::abs(intercept) < 512*n) return;
  for (unsigned y=0; y<h; ++y)
  {
    for (unsigned x=0; x<w; ++x)
    {
      const int diff = int(sirRound(intercept + mult*guide.at(x,y), 10+shift));
      Pel &v = finalY.at(x,y);
      v = Pel(std::clamp(int(v)+diff,0,1023));
    }
  }
}
} // namespace

void TrQuant::sirReconstruct(TransformUnit &tu, const CPelBuf &before, PelBuf finalY, const CPelBuf &residual)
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
  const SirWindow window(tu.lastPos[COMP_Y]);
  if (window.sparse())
  {
    const auto a = before.subBuf(b.pos(),b.size());
    PelBuf out = finalY.subBuf(b.pos(),b.size());
#if JVET_BJUT_TQ6 == 1
    sirRankTwo(residual, a, out);
#elif JVET_BJUT_TQ6 == 2
    sirRankTwo(a, a, out);
#else
    Pel extra[32*32];
    PelBuf regenerated(extra,b);
    const QpParam qp(tu,COMP_Y);
    invTransformNxN(tu,COMP_Y,regenerated,qp);
    sirRankTwo(regenerated, a, out);
#endif
    return;
  }
  const int width=int(b.width), height=int(b.height);
  Pel samples[32*32];
  PelBuf diff(samples,b);
  bool changed=false;
  for(int y=0;y<height;++y)
    for(int x=0;x<width;++x)
    {
      const int d=int(before.at(b.x+x,b.y+y))-finalY.at(b.x+x,b.y+y);
      diff.at(x,y)=Pel(d);
      changed |= d!=0;
    }
  if (!changed) return;
  CoeffBuf spectrum(m_tempCoeff,b);
  spectrum.fill(0);
  xT(tu,COMP_Y,diff,spectrum,width,height);
  const bool secondary=TU::getNstIdx(tu,COMP_Y) && !TU::isNSPTAllowed(width,height);
  if(secondary) xFwdLfnst(tu,COMP_Y,m_tempCoeff);
  const auto q=tu.getCoeffs(COMP_Y);
  const unsigned mask=window.mask();
  for(int y=0;y<height;++y)
    for(int x=0;x<width;++x)
    {
      const bool near=(x<4 && y<4) && ((mask >> (4*y+x)) & 1u);
      const int weight=q.at(x,y)!=0 ? 2 : (near ? 1 : -1);
      auto &v=spectrum.at(x,y);
      v=TCoeff(std::clamp<int64_t>(int64_t(weight)*v,-32767,32767));
    }
  if(secondary) xInvLfnst(tu,COMP_Y);
  xIT(tu,COMP_Y,spectrum,diff);
  for(int y=0;y<height;++y)
    for(int x=0;x<width;++x)
    {
      Pel &v=finalY.at(b.x+x,b.y+y);
      v=Pel(std::clamp(int(v)+int(sirRound(diff.at(x,y),3)),0,1023));
    }
}
#endif
