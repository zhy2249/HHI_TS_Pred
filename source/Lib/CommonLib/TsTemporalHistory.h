#pragma once
#include <array>
#include <cstdint>
#include <vector>
namespace TsTemporal
{
struct History
{
  int poc=-1;
  unsigned width=0,height=0,stride=0,nextCtu=0;
  bool complete=false;
  // One byte per 4x4 luma site. The three 2-bit fields hold the component peaks.
  std::vector<uint8_t> level;
#if (JVET_BJUT_TS_R74_IMPL & 1) || JVET_BJUT_TS_R82
  unsigned wordStride=0;
  std::vector<uint64_t> occupied;
#endif
  std::array<std::array<int64_t,5>,5> evidence{};
#if JVET_BJUT_TS_R92
  std::array<int64_t,3> edgeEvidence{};
#endif
#if JVET_BJUT_TS_R122
  struct Exposure
  {
    int64_t  score = 0;
    uint64_t weight = 0;
    uint64_t moment = 0;
  };
  std::array<Exposure, 14> exposure{};
#endif
#if JVET_BJUT_TS_R123
  struct Centroid
  {
    uint64_t weight = 0;
    uint64_t moment = 0;
  };
  std::array<std::array<Centroid, 11>, 3> survival{};
#endif
#if JVET_BJUT_TS_R131
  std::array<Centroid, 7> endpoint{};
#endif
#if JVET_BJUT_TS_R142
  int64_t borderScore = 0;
#endif
#if JVET_BJUT_TS_R69
  bool online=false;
  std::array<std::array<std::array<int64_t,7>,11>,6> skipBanks{};
  int64_t skipOuter=0;
#endif
};
}
