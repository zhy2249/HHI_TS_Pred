#pragma once
#include <cstdint>
namespace stage2{
struct Packet19{
 uint8_t phase,plane,lw,lh,depth,mode,skip,merge,quality;
 uint8_t sp,fr,shape,occupied,route,legal,kind;
};
static_assert(sizeof(Packet19)==16);
int regular19(unsigned key,unsigned orig,Packet19 pkt);
template<class S> inline Packet19 packet19(const S&path,int task){
 const auto&a=path.a;const auto&e=path.evidence;
 Packet19 p{};
 p.phase=a.phase;p.plane=a.plane;p.lw=a.lw;p.lh=a.lh;p.depth=a.depth;p.mode=a.mode;
 p.skip=a.skip;p.merge=a.merge;
 p.quality=32*(a.inter!=0)+std::clamp((int(a.qp)-64)/2,0,31);
 if(task==31||(task>=13&&task<=16)){
  p.kind=a.kind;p.sp=path.spectra[2];p.fr=path.spectra[3];
 }else{
  int n=a.lw+a.lh;
  auto rel=[&](int w,int h){return !w?0:std::clamp(4+n-w-h,1,7);};
  auto make=[](int x,int y){return 8*std::clamp(x,0,7)+std::clamp(y,0,7);};
  p.sp=8*rel(a.lw0,a.lh0)+rel(a.aw0,a.ah0);
  p.fr=make(e.highest[0],e.highest[1]);p.shape=make(a.qt,a.bt);
  p.occupied=make((e.support[0]+e.support[1])/2,uint16_t(e.pieces[0]+e.pieces[1]));
  p.route=make(a.channel*4+a.plane,a.mask);p.legal=std::min(63,int(a.legal));
 }
 return p;
}
}
