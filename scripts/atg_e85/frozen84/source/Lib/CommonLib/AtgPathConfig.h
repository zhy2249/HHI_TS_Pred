#pragma once
#include "CommonDef.h"
#include <cstdlib>

namespace AtgPath
{
// Decoder implementation choice, never a bitstream switch.
static inline int decoderVersion()
{
#if ENABLE_CABAC_DUMP || ENABLE_TRACING || RExt__DECODER_DEBUG_BIT_STATISTICS
  // Diagnostic decoders retain the original statistics-bearing equivalent path.
  return 0;
#endif
  const char *s = std::getenv("HHI_ATG_E82");
  if (!s) return JVET_BJUT_ATG_E82;
  if ((*s != '0' && *s != '1') || s[1] || (*s == '1' && !JVET_BJUT_ATG_E82)) return -1;
  return *s - '0';
}
inline int encoderMode()
{
  const char *s = std::getenv("HHI_ATG_E81");
  const char *newMode = std::getenv("HHI_ATG_E83");
  if (newMode && (*newMode < '0' || *newMode > '2' || newMode[1])) return -1;
  const int value = newMode ? int(*newMode - '0') : (s ? 0 : JVET_BJUT_ATG_E83);
  if (value) return (!JVET_BJUT_ATG_E83 || s) ? -1 : 4 + value;
  if (!s) return JVET_BJUT_ATG_E81;
  if (*s < '0' || *s > '4' || s[1]) return -1;
  return *s - '0';
}
constexpr unsigned code(unsigned m) { return JVET_BJUT_ATG_E83 && m == 5 ? 0xe831 : JVET_BJUT_ATG_E83 && m == 6 ? 0xe832 : m == 1 ? 0xe414 : m == 2 ? 0xe801 : m == 3 ? 0xe811 : m == 4 ? 0xe812 : 0; }
constexpr unsigned fromCode(unsigned w) { return JVET_BJUT_ATG_E83 && w == 0xe831 ? 5 : JVET_BJUT_ATG_E83 && w == 0xe832 ? 6 : w == code(1) ? 1 : w == code(2) ? 2 : w == code(3) ? 3 : w == code(4) ? 4 : 0; }
} // namespace AtgPath
