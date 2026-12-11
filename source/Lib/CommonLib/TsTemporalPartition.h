#pragma once
#include "TsTemporalTables.h"
namespace TsTemporal
{
inline thread_local const uint8_t *coefficientSlots=nullptr;
#if !(JVET_BJUT_TS_R74_IMPL & 2)
inline thread_local unsigned gateOverride=0;
#endif
inline unsigned arithmeticRow(unsigned id,unsigned nativeRow)
{
#if !(JVET_BJUT_TS_R74_IMPL & 2)
  if(gateOverride)return gateOverride-1;
#endif
  if(coefficientSlots){
    const unsigned s=coefficientSlots[id];
    if(s)return rows[s][nativeRow];
  }
  return nativeRow;
}
inline unsigned lps(unsigned row,unsigned range)
{
  return ((range*(row<256?row:511-row))>>9)+1;
}
}
