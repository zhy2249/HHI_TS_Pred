#pragma once
#include "engine.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"

#include "CommonLib/UnitTools.h"
#include "CommonLib/ContextModelling.h"
#include <array>
#include <algorithm>
namespace refinement {
using Words=std::array<uint8_t,48>;
inline unsigned logpart(unsigned x){return x?32-__builtin_clz(x):0u;}
inline uint8_t fit(unsigned x){return uint8_t(std::min(x,255u));}
// Only previously transmitted coordinates of the same transform unit are visible.
struct Spectrum{
 Words a{};
 unsigned last[3]{};
 void fresh(){a={};last[0]=last[1]=last[2]=0;}
 void expose(const TransformUnit&tu,CompID id,unsigned stage){
    a={};
    auto&cu=*tu.cu;auto&b=tu.blocks[id];
    a[0]=logpart(b.width);a[1]=logpart(b.height);a[2]=a[0]+a[1];a[3]=tu.jointCbCr;
    a[4]=unsigned(tu.depth);a[5]=cu.sbtInfo;
    a[6]=stage>=8?TU::getNstIdx(tu,id):0;
    a[7]=stage==10?unsigned(tu.mtsIdx[id]):0;
    a[8]=unsigned(cu.qp+64);a[9]=unsigned(CU::isIntra(cu))+(CU::isIntra(cu)?2*unsigned(cu.mipFlag):0);
    a[10]=unsigned(cu.skip)+2*unsigned(cu.mergeFlag)+4*unsigned(cu.affine);
    a[11]=cu.qtDepth;
    for(int j=0;j<3;j++){a[12+j]=logpart(last[j]);a[15+j]=fit(last[j]);}
    a[18]=a[12]+a[13]+a[14];a[19]=std::max(a[13],a[14]);
    a[20]=32+a[2]-a[12];a[21]=32+a[13]-a[14];a[22]=32+a[12]-a[19];a[23]=stage;
    if(stage==10){
       auto b0=tu.getCoeffs(id);
       unsigned count=0,peak=0,mass=0,X=0,Y=0,ox=0,oy=0,shape=0;
       for(int j=0;j<std::min(4,int(b.height));j++)for(int i=0;i<std::min(4,int(b.width));i++){
           unsigned t=unsigned(std::abs(b0.at(i,j)));count+=bool(t);mass+=t;
           if(t>peak){ox=i;oy=j;peak=t;}
           if(t)shape|=1u<<(i+j);
           X+=i*t;Y+=j*t;
           if(i+j<=2)a[24+3*j-j*(j-1)/2+i]=fit(t);
       }
       a[30]=logpart(peak);a[31]=logpart(mass);a[32]=count;a[33]=fit(peak);
       a[34]=fit(mass);a[35]=fit(mass-peak);a[36]=fit(mass-std::abs(b0.at(0,0)));
       a[37]=64*peak/(mass+1);a[38]=shape;a[39]=4*oy+ox;
       a[40]=fit(X);a[41]=fit(Y);a[42]=ox+oy;a[43]=fit(X+Y);
       a[44]=unsigned(X>Y);a[45]=fit(peak/(count+1));
       a[46]=fit(mass/(count+1));a[47]=fit(64*std::abs(b0.at(0,0))/(mass+1));
    }
 }
 // Same causal stencil as sigCtxIdAbs. In-pass levels above GTN_LEVEL
 // must be folded to the observed stopping threshold and its parity.
 void inspect(CoeffCodingContext &c,const TCoeff*q,int s,int budget){
   auto trim=[](TCoeff v){const int u=std::abs(v);return std::min(int(GTN_LEVEL)+(u&1),u);};
   unsigned x=c.posX(s),y=c.posY(s),w=c.width(),h=c.height();
   int v[5]{};
   if(c.nstIdx()){
      for(int j=0;j<5&&s+1+j<=c.scanPosLast();j++)v[j]=trim(q[c.blockPos(s+1+j)]);
   }else{
      auto p=q+y*w+x;
      if(x+1<w)v[0]=trim(p[1]);
      if(y+1<h)v[1]=trim(p[w]);
      if(x+2<w)v[2]=trim(p[2]);
      if(y+2<h)v[3]=trim(p[2*w]);
      if(x+1<w&&y+1<h)v[4]=trim(p[1+w]);
   }
   int mask=0,high=0,mass=0,r=0,odd=0;
   for(int j=0;j<5;j++){
       a[24+j]=v[j];high=std::max(high,v[j]);mask|=(v[j]>0)<<j;mass+=v[j];r+=v[j]>=2;odd+=v[j]&1;
   }
   a[29]=high;a[30]=mask;a[31]=mass-high;a[32]=r;a[33]=odd;a[34]=mass;
   a[35]=v[0]+v[1];a[36]=v[2]+v[3]+v[4];a[37]=std::max(v[0],v[1]);
   a[38]=32+v[0]+v[2]-v[1]-v[3];a[39]=std::min(v[0],v[1]);
   a[40]=32+2*a[35]-a[36];a[41]=std::abs(v[0]-v[1]);a[42]=std::abs(v[2]-v[3]);
   a[43]=x>y?v[0]+v[2]:v[1]+v[3];a[44]=fit(unsigned(budget));
   a[45]=fit(unsigned(budget)/(s+1));a[46]=logpart(budget);a[47]=mask&3;
 }
};
}


namespace tq2::obs {

struct Evidence
{
  uint16_t left, above, lm, am, prediction, tool, xclass, yclass, dep, type;
  uint16_t r, rr, b, bb, diag, nst;
  uint16_t pieces[2], half[2], offset[2], cover[2], thin[2], flags[2], support[2], narrow[2];
  uint16_t axis, hx, hy, ax, ay, mx, my, rev, lastX, lastY;
  uint16_t bandL, bandA, fillL, fillA, peaks[2], mean[2], strong[2], highest[2];
  uint16_t dc, top[5], px[5], py[5], total, count, gt, tr;
};
struct View
{
  uint16_t site,node,tu,phase,inter,qp,channel,lw,lh,depth,qt,bt,split,part,legal;
  uint16_t lw0,lh0,aw0,ah0,left,above,sm,mode,skip,merge,affine,td,mask,ypos,bpos,rpos;
  uint16_t plane,sub,x,y,step,nz,kind,state,ns,group,ptr,edge;

  void clearCoeff() { sub=x=y=step=nz=kind=state=ns=group=ptr=edge=0; }
  void enterPlane(unsigned stage, unsigned component)
  {
    clearCoeff();
    phase = uint16_t(stage);
    plane = uint16_t(component + 1);
  }
};

inline unsigned bits(unsigned x){return x?unsigned(32-__builtin_clz(x)):0u;}

struct State{View a{};Evidence evidence{};unsigned node=0;};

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
  a.lw = bits(blk.width);
  a.lh = bits(blk.height);
  a.depth = partitioner.currDepth;
  a.qt = partitioner.currQtDepth;
  a.bt = partitioner.currBtDepth;
  a.split = unsigned(partitioner.currPartLevel().split);
  a.part = partitioner.currPartIdx();
  for (unsigned j = 0; j < 6; ++j) a.legal |= unsigned(canSpl[j]) << j;
  const auto nearby = [&](const CodingUnit *u, uint16_t &w, uint16_t &h, uint16_t &m) {
    if (!u) return;
    w = bits(u->block(ch).width);
    h = bits(u->block(ch).height);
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
  if(l) {e.left=1+residual(*l);e.lm=typeOf(*l);}
  if(u) {e.above=1+residual(*u);e.am=typeOf(*u);}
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
}


inline void sample(Region&out,const State&p){
 const auto &a=p.a;const auto &e=p.evidence;
 const uint16_t shape[18]={a.qp,a.channel,a.lw,a.lh,a.depth,a.qt,a.bt,a.split,a.part,a.legal,a.lw0,a.lh0,a.aw0,a.ah0,a.left,a.above,e.xclass,e.yclass};
 const uint16_t geo[20]={e.lm,e.am,e.pieces[0],e.pieces[1],e.half[0],e.half[1],e.offset[0],e.offset[1],e.cover[0],e.cover[1],e.thin[0],e.thin[1],e.flags[0],e.flags[1],e.narrow[0],e.narrow[1],e.dep,e.type,e.left,e.above};
 const uint16_t fs[16]={e.bandL,e.bandA,e.fillL,e.fillA,e.peaks[0],e.peaks[1],e.mean[0],e.mean[1],e.strong[0],e.strong[1],e.highest[0],e.highest[1],e.support[0],e.support[1],e.left,e.above};
 std::copy_n(shape,18,out.size);std::copy_n(geo,20,out.geo);std::copy_n(fs,16,out.spectrum);
}

}
