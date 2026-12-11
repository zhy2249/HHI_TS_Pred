// Encoder-only. Every supported proposal is written with the repaired Current syntax.
#pragma once
#include "TsFixedPrediction.h"

namespace TsR19
{
struct Options
{
  unsigned mask;
  bool shadow;
  bool report;
  bool trace;
};

inline bool flag(const char *name)
{
  const char *value = std::getenv(name);
  if (!value || !std::strcmp(value, "0")) { return false; }
  CHECK(std::strcmp(value, "1"), "An R19 switch must be 0 or 1");
  return true;
}

inline const Options &options()
{
  static const Options config = []() {
    unsigned mask = JVET_BJUT_TS_R19_MASK;
    if (const char *value = std::getenv("TS_R19_MASK"))
    {
      CHECK(value[0] < '0' || value[0] > '7' || value[1] != '\0', "TS_R19_MASK must be one digit from 0 to 7");
      mask = unsigned(value[0] - '0');
    }
    CHECK((mask & ~unsigned(JVET_BJUT_TS_R19_MASK)) != 0, "Requested R19 candidates were not compiled");
    const bool shadow = flag("TS_R19_SHADOW");
    const bool report = flag("TS_R19_STATS") || shadow;
    const bool trace = flag("TS_R19_TRACE");
    CHECK(trace && !shadow, "R19 replay samples require shadow mode");
    CHECK(!mask && (shadow || report), "R19 observations require a nonempty candidate set");
    CHECK(mask && TsFixedPrediction::mode() != 1, "R19 uses repaired Current syntax");
    return Options{mask, shadow, report, trace};
  }();
  return config;
}

inline void announce()
{
  const auto &o = options();
  if (JVET_BJUT_TS_R19_MASK || o.mask)
  {
    std::printf("TS R19 version=owner-lattice-v1 mask=%u compiled=%d role=%s stats=%u syntax=current signal-bits=0\n",
                o.mask, JVET_BJUT_TS_R19_MASK, !o.mask ? "off" : (o.shadow ? "shadow" : "apply"), unsigned(o.report));
  }
}
}
