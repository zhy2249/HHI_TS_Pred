// TQ7 N1. This file is included only by TrQuant.cpp. All inputs belong
// to the current TU after sign recovery. No original/reference samples.
namespace tq7
{
#include "TQ7Weights.inl"

inline bool eligible(const TransformUnit &tu)
{
  const auto &b = tu.blocks[COMP_Y];
  const auto &s = *tu.cs->slice;
  return b.valid() && b.width >= 4 && b.height >= 4 && b.width <= 32 && b.height <= 32 &&
         s.m_depQuantEnabledIdc == 1 && !s.m_explicitScalingListUsed && !s.m_signDataHidingEnabledFlag &&
         s.m_sps->m_bitDepths[ChannelType::LUMA] == 10 && tu.lastPos[COMP_Y] >= 0 &&
         tu.mtsIdx[COMP_Y] != MtsType::SKIP && TU::getDelayedSignCoding(tu, COMP_Y) && !CU::isIBC(*tu.cu);
}

inline int step(int qp)
{
  static constexpr int scale[6] = { 16, 18, 20, 23, 25, 29 };
  const int j = std::clamp(qp, 0, 55);
  return std::clamp(((scale[j % 6] << (j / 6)) + 32) >> 6, 1, 48);
}

inline int16_t norm(int v, int gain, int t)
{
  int a = std::min(127, (std::abs(v) * gain + t / 2) / t);
  return int16_t(v < 0 ? -a : a);
}

inline int pulse(int v, int s)
{
  return 2 * std::clamp(v, -s, s) - std::clamp(v, -2 * s, 2 * s);
}

template<int N>
inline int dot(const int16_t *x, const int16_t *w)
{
  int v = 0;
  for (int i = 0; i < N; ++i)
  {
    v += int(x[i]) * w[i];
  }
  return v;
}

template<int N, int M>
inline void layer(const int16_t *x, const int16_t (&w)[M][N], const int32_t *bias, int16_t *out)
{
  for (int j = 0; j < M; ++j)
  {
    const int v = dot<N>(x, w[j]) + bias[j];
    out[j] = int16_t(std::clamp(v + 1024, 0, 4095 * 2048) / 2048);
  }
}

inline int response(const int16_t *h)
{
  int16_t a[32], b[16];
  layer(h, W1, B1, a);
  layer(a, W2, B2, b);
  return dot<16>(b, W3[0]);  // The output bias cancels in the odd part.
}

// Share all metadata between the two sign orientations and every sample.
// The first 51 components are odd, the last 13 are even.
inline int estimate(const int16_t *x, const int *base, int t)
{
  int16_t hp[48], hn[48];
  for (int j = 0; j < 48; ++j)
  {
    const int s = dot<51>(x, W0[j]);
    hp[j] = int16_t(std::clamp(base[j] + s + 128, 0, 4095 * 256) / 256);
    hn[j] = int16_t(std::clamp(base[j] - s + 128, 0, 4095 * 256) / 256);
  }
  const int64_t v = int64_t(response(hp) - response(hn)) * t * 16;
  const int d = int((std::abs(v) + (int64_t(1) << 26)) >> 27);
  return std::clamp(v < 0 ? -d : d, -t, t);
}

inline void synth(const TransformUnit &tu, const CPelBuf &pred, const std::vector<Pel> *lut,
                  PelBuf &res, const Pel *unit, int nz, int nu)
{
  const auto &b = tu.blocks[COMP_Y];
  const int w = b.width, h = b.height, n = w * h, qp = tu.cu->qp, t = step(qp);
  const int16_t meta[13] = {
    int16_t(CU::isIntra(*tu.cu) ? 32 : 0), 0, int16_t(std::clamp(4 * (qp - 32), -127, 127)),
    int16_t(32 * nu / nz), int16_t(std::min(127, 128 * nz / n)), int16_t(n >= 128 ? 32 : 0),
    int16_t(TU::getNstIdx(tu, COMP_Y) ? 32 : 0), int16_t(int(tu.mtsIdx[COMP_Y]) > 0 ? 32 : 0),
    int16_t(tu.lastPos[COMP_Y] == 0 ? 32 : 0), int16_t(std::min(64, 512 * nz / n)),
    int16_t(w == 4 ? 32 : 0), int16_t(h == 4 ? 32 : 0), int16_t(w == h ? 32 : 0)
  };
  int base[48];
  for (int j = 0; j < 48; ++j)
  {
    base[j] = B0[j] + dot<13>(meta, &W0[j][51]);
  }
  int z[1024], r[1024];
  for (int y = 0, i = 0; y < h; ++y)
  {
    for (int x = 0; x < w; ++x, ++i)
    {
      const int p = pred.at(x, y);
      r[i] = res.at(x, y);
      z[i] = r[i] + (lut ? (*lut)[std::clamp(p, 0, 1023)] : p);
    }
  }

  // Read frozen fields, write the inverse transform only after building
  // the contrast vector. The output is independent of sample traversal.
  for (int y = 0, i = 0; y < h; ++y)
  {
    for (int x = 0; x < w; ++x, ++i)
    {
      const int d = (y + 1 < h ? w : 0), u = (y > 0 ? -w : 0);
      const int l = (x > 0 ? -1 : 0), a = (x + 1 < w ? 1 : 0);
      const int pos[12] = { d, u, l, a, a+d, l+u, a+u, l+d,
                            w * std::min(2, h-1-y), -std::min(2, x), -w * std::min(2, y), std::min(2, w-1-x) };
      int16_t v[51];
      v[0] = norm(r[i], 8, t);
      v[1] = norm(unit[i], 16, t);
      v[2] = norm(r[i] - unit[i], 8, t);
      for (int k = 0; k < 8; ++k)
      {
        int j = i + pos[k], g = z[j] - z[i];
        v[3 + 3*k] = norm(g, 16, t);
        v[4 + 3*k] = norm(r[j] - r[i], 16, t);
        v[5 + 3*k] = norm(unit[j] - unit[i], 16, t);
        v[27 + k] = norm(pulse(g, t), 32, t);
        v[35 + k] = norm(pulse(g, 3*t), 10, t);
      }
      for (int k = 0; k < 4; ++k)
      {
        int j = i + pos[8 + k];
        v[43 + 2*k] = norm(z[j] - z[i], 16, t);
        v[44 + 2*k] = norm(r[j] - r[i], 16, t);
      }
      const int val = r[i] + estimate(v, base, t);
      res.at(x,y) = Pel(std::clamp(val, int(std::numeric_limits<Pel>::min()), int(std::numeric_limits<Pel>::max())));
    }
  }
}
} // namespace tq7

void TrQuant::invTQ7(TransformUnit &tu, CompID comp, PelBuf &res, const QpParam &qp, bool ready,
                     const CPelBuf &pred, const std::vector<Pel> *lut)
{
  if (comp != COMP_Y || !tq7::eligible(tu))
  {
    invTransformNxN(tu, comp, res, qp, ready);
    return;
  }
  const auto &b = tu.blocks[comp];
  const auto q = tu.getCoeffs(comp);
  const int n = b.area();
  CoeffBuf c(m_tempCoeff, b);
  if (!ready)
  {
    xDeQuant(tu, c, comp, qp);
  }

  // Partition the dequantized vector, not the DQ state machine. A second
  // dequantization of a masked index vector would recover different phases.
  TCoeff stash[1024];
  Pel unit[1024];
  int nz = 0, nu = 0;
  for (int i = 0; i < n; ++i)
  {
    const auto level = q.at(i % b.width, i / b.width);
    const bool one = level == 1 || level == -1;
    nz += level != 0;
    nu += one;
    stash[i] = m_tempCoeff[i];
    if (!one)
    {
      m_tempCoeff[i] = 0;
    }
  }
  if (nu > 0 && nu < nz)
  {
    PelBuf band(unit, b);
    invTransformNxN(tu, comp, band, qp, true);
  }
  std::copy_n(stash, n, m_tempCoeff);
  invTransformNxN(tu, comp, res, qp, true);
  if (nz == 0)
  {
    return;
  }
  if (nu == 0 || nu == nz)
  {
    PelBuf band(unit, b);
    if (nu == 0) { band.fill(0); }
    else         { band.copyFrom(res); }
  }
  tq7::synth(tu, pred, lut, res, unit, nz, nu);
}
