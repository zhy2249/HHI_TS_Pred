// Included only by the exported, Current-only diagnostic QuantRDOQ.cpp.
#pragma once
#include <array>
#include <cinttypes>
#include <cstring>
#include <vector>

namespace TsR18
{
using TsFixedPrediction::RateTable;

inline int method()
{
  using namespace TsFixedPrediction;
  switch (comparisonMode)
  {
    case r17Prefix:    return 1;  // Identity-price control
    case r17Price:     return 2;  // Own mapped price
    case r17Partition: return 3;  // Own and downstream mapped prices
    default:           return 0;  // Both runs of Current
  }
}

struct CutoffSink
{
  void encodeBin(unsigned, unsigned) {}
  void encodeBinEP(unsigned) {}
  void encodeRemAbsEP(unsigned, unsigned, unsigned, int) {}
};

// For a move t -> t+1, only the two ranks 1 and t+1 can exchange.
inline int64_t forwardDifference(int t, int otherParent, int child, const RateTable &table, int cut, int rice)
{
  if (!cut || otherParent > t || (child != t && child != t+1)) { return 0; }
  const int64_t gap = table.cost(t+1,rice,15,cut) - table.cost(1,rice,15,cut);
  return child == t ? gap : -gap;
}

inline int candidate(int q, int index)
{
  const int a = std::abs(q);
  if (index == 1 && a > 1) { return q > 0 ? q-1 : q+1; }
  if (index == 2 && a && a < 32767) { return q > 0 ? q+1 : q-1; }
  return q;
}

inline unsigned firstMinimum(const std::array<int64_t,3> &cost)
{
  return unsigned(std::min_element(cost.begin(),cost.end()) - cost.begin());
}

struct Grid
{
  int width, height, rice;
  int64_t weight;
  CoeffCodingContext &geometry;
  const TCoeff *src;
  TCoeff *q;
  std::vector<uint8_t> cutoff;

  int left(int p) const  { return p % width ? std::abs(q[p-1]) : 0; }
  int above(int p) const { return p >= width ? std::abs(q[p-width]) : 0; }

  const RateTable &prices(int p) const
  {
    return geometry.tsRateTable((left(p)!=0) + (above(p)!=0));
  }

  int64_t own(int p, int a, int residual, bool identity) const
  {
    using namespace TsFixedPrediction;
    const int h = identity ? 0 : std::max(left(p),above(p));
    const int64_t rate = cutoff[p] ? prices(p).cost(remap(a,h),rice,15,cutoff[p])
                                   : int64_t(riceLength(a,rice,15)) << SCALE_BITS;
    const int64_t diff = int64_t(src[p])-residual;
    return weight*diff*diff + 256*rate;
  }

  int64_t children(int p, int t) const
  {
    int64_t diff = 0;
    if (p % width + 1 < width)
    {
      const int r = p+1;
      diff += forwardDifference(t,above(r),std::abs(q[r]),prices(r),cutoff[r],rice);
    }
    if (p + width < width*height)
    {
      const int d = p+width;
      diff += forwardDifference(t,left(d),std::abs(q[d]),prices(d),cutoff[d],rice);
    }
    return 256*diff;
  }

  void freeze()
  {
    int bins = width*height*7/4;
    CutoffSink sink;
    for (int group=0; group<=geometry.lastSubSet(); ++group)
    {
      geometry.initSubblock(group);
      const int first = geometry.minSubPos(), last = geometry.maxSubPos();
      for (int s=first; s<=last; ++s)
      {
        if (q[geometry.blockPos(s)]) { geometry.setSigGroup(); break; }
      }
      if (!geometry.isSigGroup()) { continue; }
      const auto prediction = [&](int s) {
        const int p = geometry.blockPos(s);
        return std::max(left(p),above(p));
      };
      const auto path = TsFixedPrediction::replayRateCG(geometry,q,prediction,bins,rice,sink);
      for (int s=first; s<=last; ++s)
      {
        cutoff[geometry.blockPos(s)] = s<=path.pass2 ? 10 : (s<=path.pass1 ? 2 : 0);
      }
    }
  }
};

// Bounded, stratified whole-TU samples. Coefficients and residuals are kept
// only for these replay witnesses. The owner aggregates cover every trial.
inline void witness(const Grid &g, const QpParam &qp, const std::vector<TCoeff> &entry,
                    const std::array<std::vector<TCoeff>,3> &inverse, int64_t change)
{
  using namespace TsFixedPrediction;
  static thread_local bool seen[3][3][3]{};
  const int n = g.width*g.height;
  const int size = n<=16 ? 0 : (n<=64 ? 1 : 2);
  const int category = comparisonFlags ? 2 : (comparisonSwaps ? 1 : 0);
  bool &sampled = seen[method()-1][size][category];
  if (sampled) { return; }
  sampled = true;
  uint64_t scale = 0;
  static_assert(sizeof(shareScale)==sizeof(scale));
  std::memcpy(&scale,&shareScale,sizeof(scale));
  std::printf("@R18T %d %d %d %d %d %d %d %" PRIu64 " %" PRId64 " %u %u %" PRId64,
              method(),g.width,g.height,g.rice,1<<g.geometry.log2CGSize(),qp.per(true),qp.rem(true),scale,
              g.weight,comparisonSwaps,comparisonFlags,change);
  const auto pair = [](const BinFracBits &f) { std::printf(" %u %u",f.intBits[0],f.intBits[1]); };
  for (int k=0; k<3; ++k) { pair(g.geometry.tsRateTable(k).gt1); }
  const auto &table = g.geometry.tsRateTable(0);
  pair(table.parity);
  for (const auto &gt : table.gt) { pair(gt); }
  for (int p=0; p<n; ++p)
  {
    std::printf(" %d %d %d %d %d %d %d %d",int(g.geometry.blockPos(p)),int(g.cutoff[p]),
                int(g.src[p]),int(entry[p]),int(inverse[0][p]),int(inverse[1][p]),int(inverse[2][p]),int(g.q[p]));
  }
  std::printf("\n");
}

template<class Inverse>
void refine(TransformUnit &tu, const Ctx &ctx, const QpParam &qp, const TCoeff *src, TCoeff *q,
            const Inverse &dequantize)
{
  using namespace TsFixedPrediction;
  const auto &area = tu.blocks[COMP_Y];
  const int n = area.area();
  if (std::none_of(q,q+n,[](TCoeff v){ return v!=0; })) { return; }
  const auto &sps = *tu.cs->sps;
  const int rice = 1+(sps.m_spsRangeExtension.m_tsrcRicePresentFlag ? tu.cu->slice->m_tsrcIndex : 0);
  CHECK(mode()!=1 || n>1024 || sps.getMaxLog2TrDynamicRange(ChannelType::LUMA)!=15 ||
        sps.m_bitDepths[ChannelType::LUMA]!=10 || rice<1 || rice>8 || qp.per(true)<0 || qp.per(true)>12 ||
        !(shareScale>0 && shareScale<=8192) || TU::needsBlockSizeTrafoScale(tu,COMP_Y),
        "Outside the R18 regular luma experiment");
  const int64_t weight = int64_t(256*shareScale+0.5);
  CoeffCodingContext geometry(tu,COMP_Y,false,BdpcmMode::NONE);
  geometry.remRegBins = n*7/4;
  geometry.initSubblock(0);
  geometry.freezeTsRateContext(ctx);
  Grid g{int(area.width),int(area.height),rice,weight,geometry,src,q,std::vector<uint8_t>(n)};
  g.freeze();
  const std::vector<TCoeff> entry(q,q+n);
  std::array<std::vector<TCoeff>,3> inverse;
  // TS reconstruction is separable. Use the native quantizer for all three
  // candidate planes, then restore the entire coefficient array before pricing.
  for (int k=0; k<3; ++k)
  {
    for (int p=0; p<n; ++p) { q[p]=candidate(entry[p],k); }
    inverse[k].resize(n);
    CoeffBuf plane(inverse[k].data(),area);
    dequantize(plane);
  }
  std::copy(entry.begin(),entry.end(),q);
  int64_t change = 0;
  std::vector<uint8_t> selected(n);
  const bool identity = method()==1;
  int64_t before = 0;
  for (int p=0; p<n; ++p)
  {
    if (!q[p]) { continue; }
    CHECK(std::abs(q[p])>32767 || src[p]<-32768 || src[p]>32767 || (src[p]<0)!=(q[p]<0),
          "Unexpected TS support, sign or range");
    before += g.own(p,std::abs(q[p]),inverse[0][p],identity);
  }
  for (int color=0; color<3; ++color)
  {
    for (int y=0; y<g.height; ++y)
    {
      const int first = (color+y)%3;
      for (int x=first; x<g.width; x+=3)
      {
        const int p = x+y*g.width;
        if (!q[p]) { continue; }
        ++comparisonLookups;
        const int a = std::abs(q[p]);
        std::array<int64_t,3> score{};
        for (int k=0; k<3; ++k)
        {
          score[k]=g.own(p,std::abs(candidate(entry[p],k)),inverse[k][p],identity);
        }
        const unsigned local = firstMinimum(score);
        if (method()==3)
        {
          if (a>1) { score[1]-=g.children(p,a-1); }
          if (a<32767) { score[2]+=g.children(p,a); }
        }
        const unsigned best = firstMinimum(score);
        comparisonFlags += best!=local;
        comparisonSwaps += best!=0;
        selected[p]=uint8_t(best);
        q[p]=candidate(entry[p],best);
        change += score[best]-score[0];
      }
    }
  }
  int64_t after = 0;
  for (int p=0; p<n; ++p)
  {
    if (q[p]) { after += g.own(p,std::abs(q[p]),inverse[selected[p]][p],identity); }
  }
  CHECK(change>0 || (method()!=2 && after-before!=change),"R18 stencil and full energy disagree");
  witness(g,qp,entry,inverse,after-before);
}
}
