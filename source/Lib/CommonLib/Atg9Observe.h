#pragma once
#include "Atg85Config.h"
#if JVET_BJUT_ATG_E9
#include "Picture.h"
#include "Atg83Observe.h"
namespace Atg9 {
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
inline void capture(const CodingUnit &cu)
{
  if(!cu.Y().valid()||!isLuma(cu.chType))return;
  auto *pic=cu.cs->picture;
  auto &m=pic->labels9;
  if(m.poc!=pic->m_poc)m.init(*pic);
  m.store(cu.Y(),leafLabel(cu));
}
inline void query6(const CodingStructure&cs,const Partitioner&part,uint16_t *t)
{
  auto &sl=*cs.slice;
  if(sl.isIntra()||!sl.m_numRefIdx[RPL0]||!isLuma(part.chType))return;
  const auto *p=sl.getRefPic(RPL0,0);
  if(!p||p->isRefScaled(cs.pps))return;
  const auto &tmap=p->labels9;
  if(tmap.poc==p->m_poc && !tmap.cells.empty())
     queryLabels(tmap,part.currArea().Y(),t);
}

inline void sampleBase(const CodingStructure &cs,const Partitioner &part,uint16_t *t,bool rich,bool relative,bool transport)
{
  std::fill_n(t,rich?74:25,uint16_t(0));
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
  unsigned grad[4]{},step[4]{};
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
  }
  t[0]=sum/16;t[1]=hi-lo;t[2]=dx;t[3]=dy;t[4]=dmax;t[5]=peak;t[6]=delta;t[7]=curv;
  t[8]=dx+dy;t[9]=std::max(dx,dy);t[10]=std::min(dx,dy);
  t[11]=64*dx/(dx+dy+1);t[12]=Atg83::bits(std::abs(sl.m_poc-p->m_poc));
  for(int j=0;j<2;j++){
    unsigned *z=j==0?grad:step;
    unsigned high=*std::max_element(z,z+4),low=*std::min_element(z,z+4);
    unsigned i=13+j*6;
    t[i]=high;t[i+1]=low;t[i+2]=high-low;t[i+3]=std::abs(int(z[0]+z[1])-int(z[2]+z[3]));
    t[i+4]=std::abs(int(z[0]+z[2])-int(z[1]+z[3]));t[i+5]=(t[i+4]>t[i+3]);
  }
  if(!rich)return;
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
  static_assert(MV_FRACTIONAL_BITS_INTERNAL==4);
  int dx5[5]{},dy5[5]{};
  unsigned cover=0;
  const auto *slice5=p->m_cs->slice;
  unsigned minDepth=255,maxDepth=0,depSum=0,nMotion=0,isIBC=0,bi=0,lic=0,bcw=0;
  unsigned maxMotion=0,motionSum=0,refChange=0;
  int xlo=0x7fffffff,ylo=0x7fffffff,xhi=-0x7fffffff,yhi=-0x7fffffff;
  for(int j=0;j<5;j++){
    int px=x+((w*(j==4?2:2*(j&1)+1))>>2);
    int py=y+((h*(j==4?2:(j&2)+1))>>2);
    const Position pos(px,py);
    if(!p->m_cs->area.Y().contains(pos))return;
    if(!relative && sl.m_sps->m_tempPartPredEnabledFlag){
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
    if(!transport || !other)continue;
    const int ix=info.refIdx[idx];
    if(ix>=slice5->m_numRefIdx[idx])continue;
    const int base=p->m_poc-slice5->getRefPOC(idx,ix);
    const int span=p->m_poc-other->m_poc;
    if(!base||!span||std::abs(base)>2048||std::abs(span)>2048)continue;
    auto scale5=[&](int mv){
      int64_t num=int64_t(mv)*span,den=int64_t(base)*16;
      if(den<0){den=-den;num=-num;}
      int64_t q=(num+(num>=0?den/2:-den/2))/den;
      return int(std::clamp<int64_t>(q,-256,256));
    };
    dx5[j]=scale5(mvx);dy5[j]=scale5(mvy);
    cover+=int(bool(dx5[j]||dy5[j]));
  }
  if(minDepth!=255){t[57]=minDepth;t[58]=maxDepth;t[59]=maxDepth-minDepth;t[60]=depSum;t[61]=depSum+5*a0;}
  t[62]=nMotion;t[63]=bi;t[64]=isIBC;t[65]=lic;t[66]=bcw;t[67]=refChange;
  t[68]=log2p(maxMotion);t[69]=log2p(motionSum);
  if(xhi>=xlo){
    t[70]=log2p(xhi-xlo);t[71]=log2p(yhi-ylo);t[72]=log2p((xhi-xlo)+(yhi-ylo));
    t[73]=log2p((xhi-xlo)+(yhi-ylo))+a0;
  }
  if(!transport)return;
  if (!other || !isLuma(part.chType) || !p->m_cs || !p->m_cs->slice)return;
  const auto get5=[](const auto&buf,int u,int v){
    return int(buf.buf[std::clamp(v,0,int(buf.height)-1)*buf.stride+std::clamp(u,0,int(buf.width)-1)]);
  };
  struct Moments5{
    unsigned sad=0,peak=0;int dc=0;
    int low=65535,high=-65535;
    void push(int d){
      sad+=std::abs(d);peak=std::max(peak,unsigned(std::abs(d)));
      dc+=d;low=std::min(low,d);high=std::max(high,d);
    }
    unsigned spread()const{return unsigned(high-low);}
    unsigned balance()const{return sad-unsigned(std::abs(dc));}
  };
  Moments5 cold,local,along,centre,source;
  int dif[16]{};unsigned variation=0,texture=0,edge0=0,edge1=0,close=0;
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
     const int sx=x+((w*(2*i+1))>>3),sy=y+((h*(2*j+1))>>3);
     const int g=(i>>1)+2*(j>>1);
     const int u=dx5[g],v0=dy5[g],s=v.buf[sy*v.stride+sx],s1=b1.buf[sy*b1.stride+sx];
     const int f=s-s1,idx=4*j+i;
     dif[idx]=f;
     if(i)edge0+=std::abs(f-dif[idx-1]);
     if(j)edge1+=std::abs(f-dif[idx-4]);
     close+=unsigned(std::abs(f)<=2);
     const bool displaced=u!=0||v0!=0;
     const int held=displaced?get5(v,sx+u,sy+v0):s;
     const int aligned=displaced?get5(b1,sx+u,sy+v0):s1;
     local.push(s-aligned);
     centre.push(s-((dx5[4]==u&&dy5[4]==v0)?aligned:get5(b1,sx+dx5[4],sy+dy5[4])));
     along.push(displaced?held-get5(b1,sx+2*u,sy+2*v0):f);
     source.push(held-s);
     variation+=std::abs(s-int(t[0]));
     texture+=std::abs(s1-int(t[0]));
     cold.push(f);
  }
  auto bits5=[](unsigned p5){return Atg83::bits(p5);};
  auto q5=[&](unsigned p5){return 6*bits5(p5)+160-qcode;};
  auto cmp5=[&](unsigned a5,unsigned b5){return 32+bits5(a5)-bits5(b5);};
  t[106]=cold.spread();t[107]=cold.balance();t[108]=std::abs(cold.dc);t[109]=close;
  t[110]=variation;t[111]=texture;t[112]=edge0;t[113]=edge1;
  t[114]=q5(edge0+edge1)+3*a0;t[115]=q5(cold.balance())+3*a0;
  t[116]=cmp5(cold.sad,cold.balance());t[117]=cmp5(edge0+edge1,variation);
  t[118]=cmp5(cold.spread(),cold.peak);t[119]=cmp5(variation,texture);
  t[120]=q5(variation)+3*a0;t[121]=cmp5(variation,cold.sad);
  t[122]=local.sad;t[123]=centre.sad;t[124]=along.sad;t[125]=source.sad;
  t[126]=local.peak;t[127]=along.peak;t[128]=local.balance();t[129]=along.balance();
  t[130]=local.spread();t[131]=along.spread();t[132]=cover;
  const unsigned best=std::min({local.sad,centre.sad,cold.sad});
  t[133]=cmp5(local.sad,cold.sad);t[134]=cmp5(along.sad,cold.sad);t[135]=cmp5(centre.sad,local.sad);
  t[136]=cmp5(source.sad,cold.sad);t[137]=cmp5(best,variation);
  t[138]=q5(local.sad)+3*a0;t[139]=q5(along.sad)+3*a0;t[140]=q5(best);
  t[141]=q5(best)+3*a0;t[142]=cmp5(local.peak,cold.peak);t[143]=cmp5(along.sad,local.sad);



}
// Finite support, QP and motion relative features. Slot 44..51 and 57..61 are free only in S3.
template<class U> inline void projectScale(U *p)
{
  if (!p[32]) return;
  unsigned a=p[36]-Atg83::bits(p[1]);
  unsigned spread=p[72], motion=p[68];
  p[44]=p[32]+3*a;
  p[45]=p[33]+3*a;
  p[46]=p[34]+3*a;
  p[47]=p[35]+3*a;
  p[48]=p[33]+6*spread;
  p[49]=p[33]+6*motion;
  p[50]=p[34]+256-int(p[33])-6*int(spread);
  p[51]=p[35]+256-int(p[33])-6*int(motion);
  p[57]=64+p[70]-p[71];
  p[58]=64+motion-spread;
  p[59]=p[32]+6*spread;
  p[60]=p[34]+6*spread;
  p[61]=p[34]+256-int(p[35]);
}

// A source-restricted alternative to sampleBase. No reference motion state is consulted.
// Tag support: 74 to 105. One-reference rows: 0,1,12,32,36,44. Two-reference rows add
// 4,6,19..24,34,35,38,39,41,46,47,61. No other entries are read by the low-cost tables.
template<bool Pair> inline void sparseSample(const CodingStructure &cs,const Partitioner &part,uint16_t *t)
{
  auto &sl=*cs.slice;
  if(sl.isIntra()||!sl.m_numRefIdx[RPL0])return;
  const auto *p=sl.getRefPic(RPL0,0);
  if(!p || p->isRefScaled(cs.pps))return;
  const auto v=p->getRecoBuf(COMP_Y);
  const auto &q=part.currArea().Y();
  const int x=q.x,y=q.y,w=q.width,h=q.height;
  if(x<0||y<0||x+w>int(v.width)||y+h>int(v.height))return;
  const auto *other=sl.m_numRefIdx[RPL0]>1 ? sl.getRefPic(RPL0,1):nullptr;
  if(other && other->isRefScaled(cs.pps))other=nullptr;
  const auto second=other?other->getRecoBuf(COMP_Y):CPelBuf(v);
  if(v.width!=second.width||v.height!=second.height)return;
  unsigned sum=0,lo=65535,hi=0,dmax=0,delta=0,partSum[4]{};
  for(int j=0;j<4;++j){
    const int sy=y+((h*(2*j+1))>>3);
    const auto *line=v.buf+sy*v.stride;
    for(int i=0;i<4;++i){
      const int sx=x+((w*(2*i+1))>>3);
      unsigned z=unsigned(line[sx]);
      sum+=z;
      lo=std::min(lo,z);
      hi=std::max(hi,z);
      if(Pair){
        const unsigned d=unsigned(std::abs(int(z)-second.buf[sy*second.stride+sx]));
        delta+=d; dmax=std::max(dmax,d);
        partSum[(i>>1)+2*(j>>1)]+=d;
      }
    }
  }
  using Atg83::bits;
  const unsigned area=bits(w)+bits(h);
  const unsigned adj=160-unsigned(std::clamp(sl.m_iSliceQp+64,0,159));
  t[0]=sum/16;
  t[1]=hi-lo;
  t[12]=bits(std::abs(sl.m_poc-p->m_poc));
  t[32]=6*bits(hi-lo)+adj;
  t[36]=area+bits(hi-lo);
  t[44]=t[32]+3*area;
  if(Pair){
    const unsigned high=*std::max_element(partSum,partSum+4),low=*std::min_element(partSum,partSum+4);
    t[4]=dmax;
    t[6]=delta;
    t[19]=high; t[20]=low; t[21]=high-low;
    t[22]=std::abs(int(partSum[0]+partSum[1])-int(partSum[2]+partSum[3]));
    t[23]=std::abs(int(partSum[0]+partSum[2])-int(partSum[1]+partSum[3]));
    t[24]=t[23]>t[22];
    t[34]=6*bits(dmax)+adj;
    t[35]=6*bits(delta)+adj;
    t[38]=area+bits(delta);
    t[39]=32+bits(hi-lo)-bits(delta);
    t[41]=32+bits(dmax)-bits(hi-lo);
    t[46]=t[34]+3*area;
    t[47]=t[35]+3*area;
    t[61]=t[34]+256-int(t[35]);
  }
}
inline void compactSample(const CodingStructure &cs,const Partitioner &part,uint16_t *t,unsigned tier)
{
  if(tier==9){
    // This tier never reads a pixel. Zero all and only its six live entries.
    t[74]=t[75]=t[89]=t[90]=t[91]=t[92]=0;
    const auto &sl=*cs.slice;
    if(sl.isIntra()||!sl.m_numRefIdx[RPL0]||!isLuma(part.chType))return;
    const auto *p=sl.getRefPic(RPL0,0);
    if(!p||p->isRefScaled(cs.pps))return;
    const auto &map=p->labels9;
    if(map.poc!=p->m_poc||map.cells.empty())return;
    const auto &q=part.currArea().Y();
    const unsigned key=map.get(q.x+(q.width>>1),q.y+(q.height>>1));
    const unsigned area=key>>4,cls=key&15;
    if(!area)return;
    const unsigned freq=cls<4?0:1+((cls-4)%6);
    const unsigned now=Atg83::bits(q.width)+Atg83::bits(q.height)-1;
    t[74]=area;t[75]=32+now-area;t[89]=cls;t[90]=freq;
    t[91]=32+2*freq-area;t[92]=area+2*freq;
    return;
  }
  std::fill_n(t,106,uint16_t(0));
  query6(cs,part,t);
  if(tier==4||tier==6)sparseSample<false>(cs,part,t);
  if(tier==7||tier==8)sparseSample<true>(cs,part,t);
}

inline void sample(const CodingStructure &cs,const Partitioner &part,uint16_t *t,unsigned mode)
{
  if (mode>=21) std::fill_n(t+74,70,uint16_t(0));
  sampleBase(cs,part,t,mode>=16,mode>=19,mode>=21 && mode<=23);
  if (mode>=21) query6(cs,part,t);
  if(mode>=19) projectScale(t);
}
} // namespace Atg9
#endif
