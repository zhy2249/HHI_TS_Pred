#pragma once
#include "TsTemporalTables.h"
namespace TsTemporal
{
inline thread_local const uint8_t *coefficientSlots=nullptr;
inline thread_local unsigned gateOverride=0;
inline unsigned arithmeticRow(unsigned id,unsigned nativeRow)
{
  if(gateOverride)return gateOverride-1;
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
