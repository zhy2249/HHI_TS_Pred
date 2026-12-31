#pragma once
#include <cstdio>
#include <cstdlib>
#include "CommonLib/E104/Node.h"
namespace e104 {
#include "taps.inc"
struct TapRecord {
  unsigned frame,index;
  uint8_t pieces[2], half[2], offset[2], cover[2], thin[2], flags[2], narrow[2];
  uint8_t bandL, bandA, fillL, fillA, peaks[2], mean[2], strong[2], highest[2],support[2];
};
static_assert(sizeof(TapRecord)==36);
inline unsigned regIndex=0,ordinal=0;
inline void traceTaps(const CodingStructure&cs,Partitioner&part,const CodingUnit*l,const CodingUnit*a){
  static FILE *file=std::fopen(std::getenv("E104_TAPS"),"wb");
  TapRecord v{};
  v.frame=ordinal;v.index=regIndex;
  taps(v,0,l,cs,part);taps(v,1,a,cs,part);
  if(!file||std::fwrite(&v,sizeof(v),1,file)!=1)std::abort();
}
}
