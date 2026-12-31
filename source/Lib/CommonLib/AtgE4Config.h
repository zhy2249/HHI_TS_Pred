#pragma once
#include "TypeDef.h"
#include <cstdlib>
namespace AtgE4
{
// Modes 1..4 use the indicated prefix of the frozen four-lag table.
// The environment is read only at the encoder. Receivers follow the SPS.
inline int encoderMode()
{
  const char *value = std::getenv("HHI_ATG_E4");
  if (!value) return JVET_BJUT_ATG_E4;
  if (value[0] < '0' || value[0] > (JVET_BJUT_ATG_E4 == 5 ? '5' : '4') || value[1] != '\0') return -1;
  return value[0] - '0';
}
inline bool audit()
{
  const char *s = std::getenv("HHI_ATG_E4_AUDIT");
  return s && s[0] == '1' && s[1] == '\0';
}
}
