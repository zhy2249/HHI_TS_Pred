#pragma once
#include "CodingStructure.h"
#include "UnitTools.h"
#include "TsTerminalSign.h"

namespace TsTerminalSign
{
inline bool encoderEnabled()
{
  const char *s=std::getenv("TS_R52_MODE");
  if(!s)return false;
  CHECK((s[0]!='0' && s[0]!='1') || s[1],"TS_R52_MODE expects 0 or 1");
  return s[0]=='1';
}
inline bool active(const TransformUnit &tu,CompID c)
{
  return tu.cs->sps->m_tsTerminalSign && tu.cu->slice->m_depQuantEnabledIdc &&
         !tu.jointCbCr && !tu.cu->slice->m_signDataHidingEnabledFlag && TU::getDelayedSignCoding(tu,c);
}
inline int rank(const TransformUnit &tu,CompID c)
{
  if(!active(tu,c) || tu.lastPos[c]<=0)return -1;
  const auto q=tu.getCoeffs(c);
  const int dc=std::abs(int(q.at(0,0)));
  if(!dc)return -1;
  const unsigned counts=tu.numPredAreaSigns[c];
  if(dc==1)return int(counts&65535u)-1;
  if((counts>>16)==1)return 0;
  const auto size=TU::getSignPredArea(tu,c);
  int index=0;
  for(unsigned y=0;y<size.height;++y)for(unsigned x=0;x<size.width;++x)
    index+=(x||y) && std::abs(int(q.at(x,y)))>=dc;
  return index;
}
}
