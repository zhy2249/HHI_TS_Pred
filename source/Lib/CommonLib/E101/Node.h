#pragma once
#include "State.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
namespace e101 {
inline void splitView(State &p, const CodingStructure &cs, Partitioner &partitioner, const bool (&canSpl)[6],
                      const CodingUnit *left, const CodingUnit *above)
{
  auto &a = p.a;
  a = {};
  a.node = ++p.node;
  a.phase = 1;
  a.inter = !cs.slice->isIntra();
  a.qp = cs.slice->m_iSliceQp + 64;
  const auto ch = partitioner.chType;
  const auto &blk = partitioner.currArea().block(ch);
  a.channel = to_underlying(ch);
  a.lw = e101::bits(blk.width);
  a.lh = e101::bits(blk.height);
  a.depth = partitioner.currDepth;
  a.qt = partitioner.currQtDepth;
  a.bt = partitioner.currBtDepth;
  a.split = unsigned(partitioner.currPartLevel().split);
  a.part = partitioner.currPartIdx();
  for (unsigned j = 0; j < 6; ++j) a.legal |= unsigned(canSpl[j]) << j;
  const auto nearby = [&](const CodingUnit *u, uint16_t &w, uint16_t &h, uint16_t &m) {
    if (!u) return;
    w = e101::bits(u->block(ch).width);
    h = e101::bits(u->block(ch).height);
    // Mirror cu_skip_flag and cu_residual. The encoder's RDO rootCbf is private
    // for intra/PLT. The reader keeps its initial true value except when
    // cu_skip_flag clears it for a luma CU in an I slice with IBC enabled.
    const bool implicit = CU::isIntra(*u) || CU::isPLT(*u);
    const bool initial = !(u->Y().valid() && u->slice->isIntra() && u->slice->m_ibcFlag);
    const bool root = !u->skip && (implicit ? initial : (u->mergeFlag || u->rootCbf));
    m = 1 + unsigned(u->skip) + 2 * unsigned(CU::isIntra(*u)) + 4 * unsigned(root);
  };
  nearby(left, a.lw0, a.lh0, a.left);
  nearby(above, a.aw0, a.ah0, a.above);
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
inline void contact(Evidence &e,unsigned edge,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
{
  if (!u) return;
  const auto ch=part.chType;
  const auto &rect=part.currArea().block(ch);
  const auto ref=part.currArea().lumaPos();
  const unsigned slice=cs.slice->m_independentSliceIdx,tile=cs.pps->getTileIdx(ref);
  const int len=edge?rect.width:rect.height;
  const int thick=edge?rect.height:rect.width;
  const Position origin=rect.pos();
  int off=0;
  unsigned act=0,skip=0,narrow=0, weight=0, intensity=0, strong=0;
  while(u && off<len)
  {
    const auto &k=u->block(ch);
    const int span=edge?k.width:k.height;
    const int perp=edge?k.height:k.width;
    const int from=edge?k.x-rect.x:k.y-rect.y;
    const int until=std::min(len,from+span);
    if (until<=off) break;
    const int size=until-off;
    ++e.pieces[edge];
    if (!off)
    {
      e.offset[edge]=1+unsigned(from<0)+2*unsigned(from+span>len);
      e.cover[edge]=1+8*size/len;
    }
    if (until*2==len)e.half[edge]=1;
    if (until*4==len || until*4==3*len)e.flags[edge]|=1;
    unsigned fill;
    const unsigned band=spanOf(*u,fill);
    if(!off)
    {
      (edge?e.bandA:e.bandL)=band;
      (edge?e.fillA:e.fillL)=fill;
    }
    weight+=size*fill;
    intensity+=size*band;
    if (band>=4) strong+=size;
    if (band>e.highest[edge]) e.highest[edge]=band;
    if (perp<thick)narrow+=size;
    if (u->skip)skip+=size;
    if (residual(*u))act+=size;
    off=until;
    if (off==len)break;
    const Position p=edge?origin.offset(off,-1):origin.offset(-1,off);
    u=cs.getCURestricted(p,origin,slice,tile,ch);
  }
  e.peaks[edge]=intensity/len; e.mean[edge]=weight/len; e.strong[edge]=8*strong/len;
  e.thin[edge]=1+8*skip/len;
  e.support[edge]=1+8*act/len;
  e.narrow[edge]=1+8*narrow/len;
}
inline void readNeighbours(Evidence &e,const CodingUnit *l,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
{
  e={};
  if(l) {e.left=1+residual(*l);e.lm=typeOf(*l);}
  if(u) {e.above=1+residual(*u);e.am=typeOf(*u);}
  const auto &x=part.currArea().block(part.chType);
  e.xclass=unsigned(x.x/x.width)&3;
  e.yclass=unsigned(x.y/x.height)&3;
  contact(e,0,l,cs,part);contact(e,1,u,cs,part);
  e.dep=cs.slice->m_depQuantEnabledIdc;
  e.type=unsigned(cs.slice->m_uiTLayer)+1;
}

inline void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
                      const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above){
  splitView(s,cs,part,canSpl,left,above);
  readNeighbours(s.evidence,left,above,cs,part);
}
} // namespace e101
