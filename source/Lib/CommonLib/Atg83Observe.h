#pragma once
#include "Atg83Evidence.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
namespace Atg83
{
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
inline void open(Evidence &e,const CodingUnit *l,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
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
inline void predict(Evidence &e,const CodingUnit &cu)
{
  e.prediction=typeOf(cu);
  // Merge search can keep a private half-pel setting. At parse time no
  // IMV syntax has set it. Mirror the decoder's zero initialization.
  if (CU::isIntra(cu)) e.tool=0;
  else
  {
    const bool imvAvailable=cu.Y().valid() && !cu.mergeFlag &&
      (CU::isIBC(cu) || (cu.affine ? (cu.cs->sps->m_affineAmvrEnabledFlag && CU::hasSubCUNonZeroAffineMVd(cu))
                                  : (cu.cs->sps->m_AMVREnabledFlag && CU::hasSubCUNonZeroMVd(cu))));
    e.tool=1+(imvAvailable ? unsigned(cu.imv) : 0u);
  }
}
inline void stencil(Evidence &e,const CoeffCodingContext &t,const TCoeff *coeff,int s)
{
  auto val=[](TCoeff v) -> unsigned {
    const unsigned a=unsigned(std::abs(v));
    return std::min(unsigned(GTN_LEVEL)+(a&1),a);
  };
  e.lastX=t.posX(t.scanPosLast())+1;e.lastY=t.posY(t.scanPosLast())+1;
  e.nst=unsigned(t.nstIdx()!=0);
  if (e.nst)
  {
    auto at=[&](int j) { return s+j<=t.scanPosLast()?val(coeff[t.blockPos(s+j)]):0u; };
    e.r=at(1);e.rr=at(2);e.b=at(3);e.bb=at(4);e.diag=at(5);
    return;
  }
  const unsigned x=t.posX(s), y=t.posY(s), w=t.width(), h=t.height();
  const auto *p=coeff+x+y*w;
  e.r=x+1<w ? val(p[1]) : 0;
  e.rr=x+2<w ? val(p[2]) : 0;
  e.b=y+1<h ? val(p[w]) : 0;
  e.bb=y+2<h ? val(p[2*w]) : 0;
  e.diag=(x+1<w && y+1<h) ? val(p[w+1]) : 0;
}
inline void signs(Evidence &e,const TransformUnit &tu,CompID id,unsigned ng)
{
  // Magnitudes only. Use deterministic raster tie-breaking, independent of sign hiding.
  const CCoeffBuf q=tu.getCoeffs(id);
  const auto area=TU::getSignPredArea(tu,id);
  unsigned total=0;
  e.count=0;e.gt=uint16_t(std::min(255u,ng));
  e.tr=unsigned(tu.mtsIdx[id]);
  e.dc=uint16_t(std::min(4095,std::abs(q.buf[0])));
  for(int i=0;i<5;++i)e.top[i]=e.px[i]=e.py[i]=0;
  for(unsigned y=0;y<area.height;++y)
    for(unsigned x=0;x<area.width;++x)
    {
      const unsigned a=unsigned(std::abs(q.buf[y*q.stride+x]));
      if (!a) continue;
      ++e.count;
      total+=a;
      unsigned i=4;
      const unsigned value=std::min(4095u,a);
      if(value<=e.top[i]) continue;
      while(i && value>e.top[i-1])
      {
        e.top[i]=e.top[i-1];e.px[i]=e.px[i-1];e.py[i]=e.py[i-1];--i;
      }
      e.top[i]=uint16_t(value);e.px[i]=x+1;e.py[i]=y+1;
    }
  e.total=uint16_t(std::min(65535u,total));
}
} // namespace Atg83
