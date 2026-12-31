#include <unordered_map>
#pragma once
// Observation only.  Coordinates and signal classes available before split and residual.
#include "CommonLib/Picture.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Atg83Observe.h"
#include <cstdlib>
#include <cstdio>
namespace Land {
struct Packet {uint32_t frame, tick, kind, x, y, w, h, channel; uint16_t f[112];};
static_assert(sizeof(Packet)==256);
inline thread_local unsigned events=0,frame=0;
inline void record(const Packet&v){
    static FILE* f=std::fopen(std::getenv("E9_LAND"),"wb");
    std::fwrite(&v,sizeof(v),1,f);
}
inline void ref(const CodingStructure &cs,const Partitioner &part,uint16_t *t)
{
  auto &sl=*cs.slice;
  if(sl.isIntra() || !sl.m_numRefIdx[RPL0])return;
  auto *p=sl.getRefPic(RPL0,0);
  if(!p||p->isRefScaled(cs.pps))return;
  const auto v=p->getRecoBuf(COMP_Y);
  const auto &rect=part.currArea().Y();
  int x=rect.x,y=rect.y,w=rect.width,h=rect.height;
  if(x<0||y<0||x+w>int(v.width)||y+h>int(v.height))return;
  const auto *other=sl.m_numRefIdx[RPL0]>1 ? sl.getRefPic(RPL0,1):nullptr;
  if(other && other->isRefScaled(cs.pps))other=nullptr;
  auto b1=other?other->getRecoBuf(COMP_Y):CPelBuf(v);
  if (v.width!=b1.width||v.height!=b1.height)return;
  unsigned sum=0,lo=65535,hi=0,dx=0,dy=0,dmax=0,peak=0,delta=0,curv=0;
  unsigned grad[4]{},step[4]{},splits[4]{};
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
    const int xx=x+((w*(2*i+1))>>3),yy=y+((h*(2*j+1))>>3);
    const auto *q=v.buf+yy*v.stride+xx;
    unsigned value=unsigned(q[0]);
    sum+=value;lo=std::min(lo,value);hi=std::max(hi,value);
    unsigned d=unsigned(std::abs(int(value)-b1.buf[yy*b1.stride+xx]));
    unsigned sx=std::abs(int(q[0])-q[xx?-1:1]),sy=std::abs(int(q[0])-q[yy?-v.stride:v.stride]);
    dx+=sx;dy+=sy;delta+=d;dmax=std::max(dmax,d);peak=std::max(peak,sx+sy);
    unsigned group=(i>>1)+2*(j>>1);grad[group]+=sx+sy;step[group]+=d;
    if(i&&j)curv+=std::abs(int(q[0])-q[-1]-q[-v.stride]+q[-1-v.stride]);
    if((i&1)&&(j&1)&&isLuma(part.chType)&&sl.m_sps->m_tempPartPredEnabledFlag&&p->m_cs&&p->m_cs->slice&&p->m_cs->area.Y().contains(Position(xx,yy)))
      splits[group]=p->m_cs->getQtDepthInfo(Position(xx,yy)).qtDepth+1;
  }
  t[0]=sum/16;t[1]=hi-lo;t[2]=dx;t[3]=dy;t[4]=dmax;t[5]=peak;t[6]=delta;t[7]=curv;
  t[8]=dx+dy;t[9]=std::max(dx,dy);t[10]=std::min(dx,dy);
  t[11]=64*dx/(dx+dy+1);t[12]=Atg83::bits(std::abs(sl.m_poc-p->m_poc));
  for(int j=0;j<3;j++){
    unsigned *z=j==0?grad:j==1?step:splits;
    unsigned high=*std::max_element(z,z+4),low=*std::min_element(z,z+4);
    unsigned i=13+j*6;
    t[i]=high;t[i+1]=low;t[i+2]=high-low;t[i+3]=std::abs(int(z[0]+z[1])-int(z[2]+z[3]));
    t[i+4]=std::abs(int(z[0]+z[2])-int(z[1]+z[3]));t[i+5]=(t[i+4]>t[i+3]);
  }
  t[31]=1;
  // Locally normalised contrast and activity. All values are available on entry to the node.
  auto log2p=[](unsigned v){return Atg83::bits(v);};
  const unsigned a0=log2p(w)+log2p(h);
  const unsigned qcode=unsigned(std::clamp(sl.m_iSliceQp+64,0,159));
  const unsigned rng=hi-lo;
  t[32]=6*log2p(rng)+160-qcode;
  t[33]=6*log2p(dx+dy)+160-qcode;
  t[34]=6*log2p(dmax)+160-qcode;
  t[35]=6*log2p(delta)+160-qcode;
  t[36]=a0+log2p(rng);
  t[37]=a0+log2p(dx+dy);
  t[38]=a0+log2p(delta);
  t[39]=32+log2p(rng)-log2p(delta);
  t[40]=32+log2p(rng)-log2p(dx+dy);
  t[41]=32+log2p(dmax)-log2p(rng);
  t[42]=32+log2p(peak)-log2p(dmax);
  t[43]=32+log2p(curv)-log2p(dx+dy);
  if (!p->m_cs || !p->m_cs->slice || !isLuma(part.chType))return;
  unsigned minDepth=255,maxDepth=0,depSum=0,nMotion=0,isIBC=0,bi=0,lic=0,bcw=0;
  unsigned maxMotion=0,motionSum=0,refChange=0;
  int xlo=0x7fffffff,ylo=0x7fffffff,xhi=-0x7fffffff,yhi=-0x7fffffff;
  for(int j=0;j<5;j++){
    int px=x+((w*(j==4?2:2*(j&1)+1))>>2);
    int py=y+((h*(j==4?2:(j&2)+1))>>2);
    const Position pos(px,py);
    if(!p->m_cs->area.Y().contains(pos))return;
    if(sl.m_sps->m_tempPartPredEnabledFlag){
       auto d=p->m_cs->getQtDepthInfo(pos);
       unsigned dep=2*d.qtDepth+d.mttDepth;
       minDepth=std::min(minDepth,dep);maxDepth=std::max(maxDepth,dep);depSum+=dep;
       if(j==4){
          t[44]=d.minQtDepth;t[45]=d.qtDepth;t[46]=d.maxBtDepth;t[47]=d.mttDepth;
          t[48]=dep;t[49]=a0+dep;t[50]=32+int(d.qtDepth)-int(part.currQtDepth);
          t[51]=32+int(d.mttDepth)-int(part.currBtDepth);
       }
    }
    const MotionInfo &info=p->m_cs->getMotionInfo(pos);
    if(info.isIBCmot){++isIBC;continue;}
    if(!info.isInter)continue;
    ++nMotion;bi+=info.interDir==3;lic+=info.usesLIC;bcw+=info.bcwIdx!=0;
    auto idx=info.refIdx[RPL0]>=0 ? RPL0:RPL1;
    if(info.refIdx[idx]<0)continue;
    int mvx=info.mv[idx].getHor(),mvy=info.mv[idx].getVer();
    unsigned mag=unsigned(std::abs(mvx)+std::abs(mvy));
    xlo=std::min(xlo,mvx);xhi=std::max(xhi,mvx);
    ylo=std::min(ylo,mvy);yhi=std::max(yhi,mvy);
    maxMotion=std::max(maxMotion,mag);motionSum+=mag;
    refChange+=info.refIdx[idx]>0;
    if(j==4){
       t[52]=log2p(mag)+1;t[53]=log2p(std::abs(mvx));t[54]=log2p(std::abs(mvy));
       t[55]=info.interDir;t[56]=info.refIdx[idx]+1;
    }
  }
  if(minDepth!=255){t[57]=minDepth;t[58]=maxDepth;t[59]=maxDepth-minDepth;t[60]=depSum;t[61]=depSum+5*a0;}
  t[62]=nMotion;t[63]=bi;t[64]=isIBC;t[65]=lic;t[66]=bcw;t[67]=refChange;
  t[68]=log2p(maxMotion);t[69]=log2p(motionSum);
  if(xhi>=xlo){
    t[70]=log2p(xhi-xlo);t[71]=log2p(yhi-ylo);t[72]=log2p((xhi-xlo)+(yhi-ylo));
    t[73]=log2p((xhi-xlo)+(yhi-ylo))+a0;
  }


}
// One byte per 4x4 luma support. Store only after the entire CU has been parsed.
inline uint8_t leafLabel(const CodingUnit&cu)
{
  unsigned area=std::min(15u,Atg83::bits(cu.Y().width)+Atg83::bits(cu.Y().height)-1u);
  if(cu.skip)return uint8_t(16*area);
  if(CU::isPLT(cu)||!cu.firstTU)return uint8_t(16*area+1u);
  unsigned fill;
  const unsigned b=Atg83::spanOf(cu,fill);
  const unsigned intra=CU::isIntra(cu)||CU::isIBC(cu);
  const unsigned code=b ? 4u+intra*6u+std::min(5u,(b-1)>>1)
                        : intra?3u:Atg83::residual(cu)?2u:1u;
  return uint8_t(16*area+code);
}
struct Map6 {
  int poc=-99999;
  int stride=0,lines=0;
  std::vector<uint8_t> cells;
  void init(const Picture&pic){
    poc=pic.m_poc;
    stride=(pic.getPicWidthInLumaSamples()+3)/4;
    lines=(pic.getPicHeightInLumaSamples()+3)/4;
    cells.assign(size_t(stride)*lines,0);
  }
  void store(const CodingUnit&cu){
    const auto &q=cu.Y();
    const uint8_t label=leafLabel(cu);
    unsigned lo=unsigned(q.x)>>2,hi=std::min(unsigned(stride),(unsigned(q.x)+q.width+3)>>2);
    for(unsigned v=unsigned(q.y)>>2;v<std::min(unsigned(lines),(unsigned(q.y)+q.height+3)>>2);++v)
       if(lo<hi)std::fill(cells.begin()+size_t(v)*stride+lo,cells.begin()+size_t(v)*stride+hi,label);
  }
  unsigned get(int x,int y)const{
    if(x<0||y<0||x/4>=stride||y/4>=lines)return 0;
    return cells[size_t(y/4)*stride+x/4];
  }
};
inline void queryLabels(const Map6&map,const CompArea&q,uint16_t *t)
{
  unsigned minA=16,maxA=0,sumA=0,small=0,large=0,ia=0,skip=0,active=0,full=0;
  unsigned cnt=0,peak=0,total=0,ax[4]{},bx[4]{};
  const unsigned now=Atg83::bits(q.width)+Atg83::bits(q.height)-1;
  for(unsigned k=0;k<5;k++){
    int cx=q.x+((q.width*(k==4?2:2*(k&1)+1))>>2);
    int cy=q.y+((q.height*(k==4?2:(k&2)+1))>>2);
    unsigned key=map.get(cx,cy),area=key>>4,cls=key&15;
    if (!area)continue;
    unsigned freq=cls<4?0:1+((cls-4)%6);
    minA=std::min(minA,area);maxA=std::max(maxA,area);
    sumA+=area;small+=area<now;large+=area>now;++cnt;
    ia+=cls==3||cls>=10;skip+=cls==0;active+=cls>=4;full+=freq>=3;
    peak=std::max(peak,freq);total+=freq;
    if(k<4){ax[k]=area;bx[k]=freq;}
    else{
       t[74]=area;t[75]=32+now-area;
       t[89]=cls;t[90]=freq;t[91]=32+2*freq-area;t[92]=area+2*freq;
    }
  }
  if(!cnt)return;
  auto gap=[](unsigned x,unsigned y){return unsigned(std::abs(int(x)-int(y)));};
  t[76]=minA;t[77]=maxA;t[78]=maxA-minA;t[79]=sumA;
  t[80]=32+now-minA;t[81]=32+now-maxA;t[82]=96+now*cnt-sumA;
  t[83]=small;t[84]=large;
  t[85]=gap(ax[0]+ax[1],ax[2]+ax[3]);t[86]=gap(ax[0]+ax[2],ax[1]+ax[3]);
  t[87]=t[85]>t[86];t[88]=cnt;
  t[93]=ia;t[94]=skip;t[95]=active;t[96]=full;
  t[97]=peak;t[98]=total;t[99]=96+total*2-sumA;
  t[100]=gap(bx[0]+bx[1],bx[2]+bx[3]);t[101]=gap(bx[0]+bx[2],bx[1]+bx[3]);
  t[102]=t[100]>t[101];t[103]=32+peak-t[90];
  t[104]=32+t[90]*cnt-total;t[105]=peak+now;
}
inline thread_local std::unordered_map<const Picture*,Map6> store6;
inline void capture(const CodingUnit &cu)
{
  if(!cu.Y().valid()||!isLuma(cu.chType))return;
  auto *pic=cu.cs->picture;
  auto &m=store6[pic];
  if(m.poc!=pic->m_poc)m.init(*pic);
  m.store(cu);
}
inline void query6(const CodingStructure&cs,const Partitioner&part,uint16_t *t)
{
  auto &sl=*cs.slice;
  if(sl.isIntra()||!sl.m_numRefIdx[RPL0]||!isLuma(part.chType))return;
  const auto *p=sl.getRefPic(RPL0,0);
  if(!p||p->isRefScaled(cs.pps))return;
  auto it=store6.find(p);
  if(it!=store6.end()&&it->second.poc==p->m_poc)
     queryLabels(it->second,part.currArea().Y(),t);
}

inline void enter(CodingStructure&cs,Partitioner&part,const CodingUnit*l,const CodingUnit*u){
    const auto&rect=part.currArea().block(part.chType);
    Packet v{frame,events,1,unsigned(rect.x),unsigned(rect.y),rect.width,rect.height,unsigned(part.chType),{}};
    ref(cs,part,v.f);query6(cs,part,v.f);record(v);
}
inline void current(CodingUnit&){}
}
