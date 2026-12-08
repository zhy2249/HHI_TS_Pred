// Private observer shared by the two rebuilt translation units.
#pragma once

namespace R16OwnerProbe
{
enum class Phase { outside, parent, corrected, replay };
inline thread_local Phase phase = Phase::outside;
inline thread_local unsigned hits = 0;

inline bool useCorrectedPrice()
{
  if (phase != Phase::outside) { ++hits; }
  return phase == Phase::corrected;
}
}
