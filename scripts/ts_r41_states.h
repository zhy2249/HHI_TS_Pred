#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Rom.h"
#include <vector>
namespace TsR41
{
struct State
{
  const TransformUnit *owner=nullptr;
  std::vector<int8_t> phase;
  std::vector<int> magnitude;
  uint64_t table=0;
  void start(const TransformUnit &tu,CompID c,int n,uint64_t t)
  {
    if(c!=COMP_Y)return;
    owner=&tu;table=t;phase.assign(n,-1);magnitude.assign(n,-1);
  }
  void note(const TransformUnit &tu,CompID c,unsigned pos,int s,int idx)
  {
    if(c!=COMP_Y)return;
    CHECK(owner!=&tu,"R41 interleaved DQ calls");phase.at(pos)=int8_t(s&1);magnitude.at(pos)=idx;
  }
  void verify(const TransformUnit &tu) const
  {
    const auto q=tu.getCoeffs(COMP_Y);const int n=q.width*q.height;
    CHECK(owner!=&tu || int(phase.size())!=n || table!=g_stateTransTab[tu.cu->slice->m_depQuantEnabledIdc],"Wrong native DQ owner");
    const auto *scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(q.width)][gp_sizeIdxInfo->idxFrom(q.height)];
    int s=0;for(int j=n-1;j>=0;--j)
    {
      const int pos=scan[j].idx,v=q.buf[pos];if(v)
        CHECK(phase[pos]!=(s&1) || magnitude[pos]!=2*std::abs(v)-(s&1),"DQ dequant and independent parity path diverged");
      s=int((table>>((s<<3)+((v&1)<<2)))&15);
    }
  }
};
inline thread_local State state;
}
