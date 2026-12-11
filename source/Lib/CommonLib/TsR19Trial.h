#pragma once
#include "TsR19Config.h"
#if JVET_BJUT_TS_R19_MASK
#include <array>
#include <mutex>
#include <vector>

struct TransformUnit;

namespace TsR19
{
// The original quantizer still runs on every replay. Only its final level plane
// is substituted, before absSum, inverse transform and full-owner CABAC pricing.
struct Candidate
{
  unsigned role;
  std::vector<TCoeff> levels;
};

struct Trial
{
  const TransformUnit *tu;
  double distortionScale;
  unsigned mask;
  std::vector<Candidate> candidates;
  const Candidate *inject = nullptr;
  bool collect = true;
  bool visited = false;
  std::array<unsigned, 3> representative{};
};

inline thread_local Trial *activeTrial = nullptr;
inline std::mutex &traceOutputMutex() { static std::mutex mutex; return mutex; }

struct TrialScope
{
  explicit TrialScope(Trial &trial)
  {
    CHECK(activeTrial != nullptr, "Nested R19 transform trial");
    activeTrial = &trial;
  }
  ~TrialScope() { activeTrial = nullptr; }
  TrialScope(const TrialScope &) = delete;
  TrialScope &operator=(const TrialScope &) = delete;
};
}
#endif
