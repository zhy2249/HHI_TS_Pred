#pragma once
#include "AtgPathConfig.h"

// E8.4 F2 changes the evaluation order of the frozen E8.3-F decoder only.
// A diagnostic decoder or a build without the predecessors keeps the reference path.
#ifndef JVET_BJUT_ATG_E84
#if JVET_BJUT_ATG_E83 && JVET_BJUT_ATG_E82
#define JVET_BJUT_ATG_E84 1
#else
#define JVET_BJUT_ATG_E84 0
#endif
#endif
#if (JVET_BJUT_ATG_E84 != 0 && JVET_BJUT_ATG_E84 != 1) || (JVET_BJUT_ATG_E84 && (!JVET_BJUT_ATG_E82 || !JVET_BJUT_ATG_E83))
#error "E8.4 requires a 0/1 switch and the E8.3 and E8.2 decoders when enabled"
#endif

namespace Atg84
{
inline int requested()
{
  const bool available = JVET_BJUT_ATG_E84 && AtgPath::decoderVersion() == 1;
  const char *value = std::getenv("HHI_ATG_E84");
  if (!value) return int(available);
  if ((*value != '0' && *value != '1') || value[1] || (*value == '1' && !available)) return -1;
  return *value - '0';
}
} // namespace Atg84
