#pragma once
#include "CommonDef.h"
#include <cstdlib>

namespace AtgPath
{
inline int encoderMode()
{
  const char *s = std::getenv("HHI_ATG_E81");
  if (!s) return JVET_BJUT_ATG_E81;
  if (*s < '0' || *s > '4' || s[1]) return -1;
  return *s - '0';
}
constexpr unsigned code(unsigned m) { return m == 1 ? 0xe414 : m == 2 ? 0xe801 : m == 3 ? 0xe811 : m == 4 ? 0xe812 : 0; }
constexpr unsigned fromCode(unsigned w) { return w == code(1) ? 1 : w == code(2) ? 2 : w == code(3) ? 3 : w == code(4) ? 4 : 0; }
} // namespace AtgPath
