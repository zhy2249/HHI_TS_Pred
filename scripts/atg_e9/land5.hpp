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


// Diagnostic only. t[74..89] uses the previous co-located stencil, t[90..111] uses past motion.
// "other" may be absent for the first inter picture. No use of any unparsed syntax.
  if (!other || !isLuma(part.chType) || !p->m_cs || !p->m_cs->slice)return;
  static_assert(MV_FRACTIONAL_BITS_INTERNAL==4);
  int dx5[5]{},dy5[5]{};
  unsigned cover=0;
  const auto *slice5=p->m_cs->slice;
  for(int k=0;k<5;k++){
    int cx=x+((w*(k==4?2:2*(k&1)+1))>>2);
    int cy=y+((h*(k==4?2:(k&2)+1))>>2);
    if (!p->m_cs->area.Y().contains(Position(cx,cy)))return;
    const auto &info=p->m_cs->getMotionInfo(Position(cx,cy));
    if(!info.isInter || info.isIBCmot)continue;
    auto l=info.refIdx[RPL0]>=0?RPL0:RPL1;
    const int ix=info.refIdx[l];
    if(ix<0||ix>=slice5->m_numRefIdx[l])continue;
    const int base=p->m_poc-slice5->getRefPOC(l,ix);
    const int span=p->m_poc-other->m_poc;
    if(!base||!span||std::abs(base)>2048||std::abs(span)>2048)continue;
    auto scale5=[&](int mv){
      int64_t num=int64_t(mv)*span,den=int64_t(base)*16;
      if(den<0){den=-den;num=-num;}
      int64_t q=(num+(num>=0?den/2:-den/2))/den;
      return int(std::clamp<int64_t>(q,-256,256));
    };
    dx5[k]=scale5(info.mv[l].getHor());dy5[k]=scale5(info.mv[l].getVer());
    cover+=int(bool(dx5[k]||dy5[k]));
  }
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
     const int u=dx5[g],v0=dy5[g],s=get5(v,sx,sy),s1=get5(b1,sx,sy);
     const int f=s-s1,idx=4*j+i;
     dif[idx]=f;
     if(i)edge0+=std::abs(f-dif[idx-1]);
     if(j)edge1+=std::abs(f-dif[idx-4]);
     close+=unsigned(std::abs(f)<=2);
     int held=get5(v,sx+u,sy+v0);
     local.push(s-get5(b1,sx+u,sy+v0));
     centre.push(s-get5(b1,sx+dx5[4],sy+dy5[4]));
     along.push(held-get5(b1,sx+2*u,sy+2*v0));
     source.push(held-s);
     variation+=std::abs(s-int(t[0]));
     texture+=std::abs(s1-int(t[0]));
     cold.push(f);
  }
  auto bits5=[](unsigned p5){return Atg83::bits(p5);};
  auto q5=[&](unsigned p5){return 6*bits5(p5)+160-qcode;};
  auto cmp5=[&](unsigned a5,unsigned b5){return 32+bits5(a5)-bits5(b5);};
  t[74]=cold.spread();t[75]=cold.balance();t[76]=std::abs(cold.dc);t[77]=close;
  t[78]=variation;t[79]=texture;t[80]=edge0;t[81]=edge1;
  t[82]=q5(edge0+edge1)+3*a0;t[83]=q5(cold.balance())+3*a0;
  t[84]=cmp5(cold.sad,cold.balance());t[85]=cmp5(edge0+edge1,variation);
  t[86]=cmp5(cold.spread(),cold.peak);t[87]=cmp5(variation,texture);
  t[88]=q5(variation)+3*a0;t[89]=cmp5(variation,cold.sad);
  t[90]=local.sad;t[91]=centre.sad;t[92]=along.sad;t[93]=source.sad;
  t[94]=local.peak;t[95]=along.peak;t[96]=local.balance();t[97]=along.balance();
  t[98]=local.spread();t[99]=along.spread();t[100]=cover;
  const unsigned best=std::min({local.sad,centre.sad,cold.sad});
  t[101]=cmp5(local.sad,cold.sad);t[102]=cmp5(along.sad,cold.sad);t[103]=cmp5(centre.sad,local.sad);
  t[104]=cmp5(source.sad,cold.sad);t[105]=cmp5(best,variation);
  t[106]=q5(local.sad)+3*a0;t[107]=q5(along.sad)+3*a0;t[108]=q5(best);
  t[109]=q5(best)+3*a0;t[110]=cmp5(local.peak,cold.peak);t[111]=cmp5(along.sad,local.sad);

}
inline void enter(CodingStructure&cs,Partitioner&part,const CodingUnit*l,const CodingUnit*u){
    const auto&rect=part.currArea().block(part.chType);
    Packet v{frame,events,1,unsigned(rect.x),unsigned(rect.y),rect.width,rect.height,unsigned(part.chType),{}};
    ref(cs,part,v.f);record(v);
}
inline void current(CodingUnit&){}
}
