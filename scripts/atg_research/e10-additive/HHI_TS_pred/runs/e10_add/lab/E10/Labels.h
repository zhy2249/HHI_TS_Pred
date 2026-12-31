#pragma once
#include "CommonLib/CommonDef.h"
#if JVET_BJUT_ATG_E10
#include <vector>
#include <algorithm>
#include <cstdint>
namespace e10 {
struct Map6 {
  int poc=-99999;
  int stride=0,lines=0;
  std::vector<uint8_t> cells;
  template<class P> void init(const P&pic){
    poc=pic.m_poc;
    stride=(pic.getPicWidthInLumaSamples()+3)/4;
    lines=(pic.getPicHeightInLumaSamples()+3)/4;
    cells.assign(size_t(stride)*lines,0);
  }
  template<class Rect> void store(const Rect&q,uint8_t label){
    unsigned lo=unsigned(q.x)>>2,hi=std::min(unsigned(stride),(unsigned(q.x)+q.width+3)>>2);
    for(unsigned v=unsigned(q.y)>>2;v<std::min(unsigned(lines),(unsigned(q.y)+q.height+3)>>2);++v)
       if(lo<hi)std::fill(cells.begin()+size_t(v)*stride+lo,cells.begin()+size_t(v)*stride+hi,label);
  }
  unsigned get(int x,int y)const{
    if(x<0||y<0||x/4>=stride||y/4>=lines)return 0;
    return cells[size_t(y/4)*stride+x/4];
  }
};
} // namespace e10
#endif
