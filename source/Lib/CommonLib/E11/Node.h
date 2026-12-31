#pragma once
#include "State.h"
#include "E11Graph.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
namespace e11 {
inline void splitView(State &p, const CodingStructure &cs, Partitioner &partitioner, const bool (&canSpl)[6],
                      const CodingUnit *left, const CodingUnit *above)
{
  auto &a = p.a;
  a = {};
  p.qpReady=true;
  a.phase = 1;
  a.inter = !cs.slice->isIntra();
  a.qp = cs.slice->m_iSliceQp + 64;
  const auto ch = partitioner.chType;
  const auto &blk = partitioner.currArea().block(ch);
  a.channel = to_underlying(ch);
  a.lw = e11::bits(blk.width);
  a.lh = e11::bits(blk.height);
  a.depth = partitioner.currDepth;
  a.qt = partitioner.currQtDepth;
  a.bt = partitioner.currBtDepth;
  a.split = unsigned(partitioner.currPartLevel().split);
  a.part = partitioner.currPartIdx();
  for (unsigned j = 0; j < 6; ++j) a.legal |= unsigned(canSpl[j]) << j;
  const auto nearby = [&](const CodingUnit *u, uint16_t &w, uint16_t &h) {
    if (!u) return;
    w = e11::bits(u->block(ch).width);
    h = e11::bits(u->block(ch).height);
  };
  nearby(left, a.lw0, a.lh0);
  nearby(above, a.aw0, a.ah0);
}
inline unsigned typeOf(const CodingUnit &cu)
{
  if (CU::isIntra(cu))
    return cu.mipFlag ? 2 : cu.dimdFlag ? 3 : cu.timdFlag ? 4 : cu.sgpm ? 5 : 1;
  if (CU::isIBC(cu)) return 6;
  return cu.skip ? 7 : cu.affine ? 8 : cu.mergeFlag ? 9 : 10;
}
inline unsigned residual(const CodingUnit &cu)
{
  if (cu.skip || CU::isPLT(cu) || !cu.firstTU) return 0;
  const auto &tu=*cu.firstTU;
  unsigned y = tu.blocks[COMP_Y].valid() && TU::getCbf(tu,COMP_Y);
  unsigned b = tu.blocks[COMP_Cb].valid() && TU::getCbf(tu,COMP_Cb);
  unsigned r = tu.blocks[COMP_Cr].valid() && TU::getCbf(tu,COMP_Cr);
  return y+2*b+4*r;
}
// A TU with no signalled last position contributes no frequency evidence.
inline unsigned spanOf(const CodingUnit &cu,unsigned &fill)
{
  fill=0;
  if (cu.skip || CU::isPLT(cu) || !cu.firstTU) return 0;
  const auto &tu=*cu.firstTU;
  const auto id=tu.blocks[COMP_Y].valid() ? COMP_Y : COMP_Cb;
  if (!tu.blocks[id].valid() || !TU::getCbf(tu,id) || tu.mtsIdx[id]==MtsType::SKIP) return 0;
  const unsigned area=tu.blocks[id].area();
  const int last=tu.lastPos[id];
  if (unsigned(last)>=area) return 0;
  const unsigned scale=bits(unsigned(last)+1);
  fill=1+std::min(16u,16*scale/bits(area));
  return scale;
}
// One already available contact, then the lower median of the remaining segment.
// Exact moments if the remaining segment is homogeneous. Never examines pixels.
template<class E>
inline void taps(E &e,unsigned edge,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part){
  if(!u)return;
  const auto ch=part.chType;
  const auto &rect=part.currArea().block(ch);
  const Position base=rect.pos();
  const int len=edge?rect.width:rect.height,thick=edge?rect.height:rect.width;
  const auto &k=u->block(ch);
  const int span=edge?k.width:k.height,from=edge?k.x-rect.x:k.y-rect.y;
  const int end=std::min(len,from+span);
  if(end<=0)return;
  e.offset[edge]=1+unsigned(from<0)+2*unsigned(from+span>len);
  e.cover[edge]=1+8*end/len;
  unsigned fill0=0;
  const unsigned band0=spanOf(*u,fill0);
  (edge?e.bandA:e.bandL)=band0;
  (edge?e.fillA:e.fillL)=fill0;
  auto mark=[&](int j){
    if(j*2==len)e.half[edge]=1;
    if(j*4==len||j*4==3*len)e.flags[edge]=1;
  };
  mark(end);
  e.pieces[edge]=1;
  unsigned intensity=end*band0,weight=end*fill0,act=residual(*u)?end:0;
  unsigned fine=((edge?k.height:k.width)<thick)?end:0,skip=u->skip?end:0,high=band0;
  unsigned strong=band0>=4?end:0;
  if(end<len){
    const int t=end+(len-end-1)/2;
    const Position p=edge?base.offset(t,-1):base.offset(-1,t);
    const auto *v=cs.getCURestricted(p,base,cs.slice->m_independentSliceIdx,cs.pps->getTileIdx(part.currArea().lumaPos()),ch);
    if(v){
      const auto &b=v->block(ch);
      const int at=edge?b.x-rect.x:b.y-rect.y;
      const int stop=std::min(len,at+int(edge?b.width:b.height));
      if(at>=end&&at<=t&&stop>t){
        mark(at);mark(stop);
        e.pieces[edge]=2+int(at>end)+int(stop<len);
        unsigned fill=0;
        const unsigned band=spanOf(*v,fill);
        const unsigned rem=len-end;
        intensity+=rem*band;weight+=rem*fill;high=std::max(high,band);
        if(band>=4)strong+=rem;
        if((edge?b.height:b.width)<thick)fine+=rem;
        if(v->skip)skip+=rem;
        if(residual(*v))act+=rem;
      }
    }
  }
  e.peaks[edge]=intensity/len;e.mean[edge]=weight/len;e.highest[edge]=high;e.strong[edge]=8*strong/len;
  e.thin[edge]=1+8*skip/len;e.support[edge]=1+8*act/len;e.narrow[edge]=1+8*fine/len;
}

inline void readNeighbours(Evidence &e,const CodingUnit *l,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
{
  e={};
  if(l) {e.left=1+residual(*l);}
  if(u) {e.above=1+residual(*u);}
  const auto &x=part.currArea().block(part.chType);
  e.xclass=unsigned(x.x/x.width)&3;
  e.yclass=unsigned(x.y/x.height)&3;
  taps(e,0,l,cs,part);taps(e,1,u,cs,part);
  e.dep=cs.slice->m_depQuantEnabledIdc;
  e.type=unsigned(cs.slice->m_uiTLayer)+1;
}

inline void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
                      const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above){
  splitView(s,cs,part,canSpl,left,above);
  readNeighbours(s.evidence,left,above,cs,part);
  orbit::observe(s.geometry,left,above,part);
  s.ledger.enter();
}
} // namespace e11
