#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/TsTerminalSign.h"
#include <cstdio>
namespace TsR52Topology
{
inline void record(const CodingUnit &cu)
{
  if(!cu.firstTU || !cu.lastTU)return;
  for(const auto &tu:CU::traverseTUs(cu))for(unsigned ci=0;ci<tu.blocks.size();++ci)
  {
    CompID c=CompID(ci);const auto &a=tu.blocks[c];if(!a.valid())continue;
    if(CS::isDualITree(*cu.cs) && cu.chType!=toChannelType(c))continue;
    const bool cbf=TU::getCbf(tu,c) && (CU::isIntra(cu)||cu.rootCbf);
    uint64_t hash=14695981039346656037ULL;
    unsigned nz=0,dcmag=0;
    if(cbf && !CU::isPLT(cu)){
      auto q=tu.getCoeffs(c);dcmag=std::abs(int(q.at(0,0)));
      for(int y=0;y<q.height;++y)for(int x=0;x<q.width;++x){int v=q.at(x,y);hash=TsTerminalSign::mix(hash,v);nz+=v!=0;}
    }
    bool eligible=cbf && dcmag && tu.lastPos[c]>0 && cu.slice->m_depQuantEnabledIdc && !tu.jointCbCr &&
                  !cu.slice->m_signDataHidingEnabledFlag && TU::getDelayedSignCoding(tu,c);
    std::fprintf(stderr,"R52_LEAF %d %u %d %d %u %u %d %d %d %d %d %d %u %d %d %u %llu\n",
      cu.slice->m_poc,ci,a.x,a.y,a.width,a.height,int(cu.predMode),int(cu.qp),int(cu.skip),int(cu.mergeFlag),
      int(tu.mtsIdx[c]),int(tu.jointCbCr),nz,tu.lastPos[c],int(eligible),dcmag,(unsigned long long)hash);
  }
}
}
