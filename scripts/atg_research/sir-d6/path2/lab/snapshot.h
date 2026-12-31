#pragma once
#include <cstdint>
namespace st2 {
struct Snapshot{
 uint16_t sp[24],path[21],fr[16];
};
static_assert(sizeof(Snapshot)==122);
template<class T>inline void snapshot(Snapshot& out,const T& s,unsigned mask){
 const auto &a=s.a;const auto &e=s.evidence;
 if(mask&2){
  out.sp[0]=a.lw0;out.sp[1]=a.lh0;out.sp[2]=a.aw0;out.sp[3]=a.ah0;
  out.sp[4]=e.left;out.sp[5]=e.above;
  for(int i=0;i<2;i++){
   out.sp[6+i]=e.pieces[i];out.sp[8+i]=e.half[i];out.sp[10+i]=e.offset[i];out.sp[12+i]=e.cover[i];
   out.sp[14+i]=e.thin[i];out.sp[16+i]=e.flags[i];out.sp[18+i]=e.support[i];out.sp[20+i]=e.narrow[i];
  }
  out.sp[22]=uint16_t(e.pieces[0]+e.pieces[1]);out.sp[23]=uint16_t((e.left>0)+2*(e.above>0));
 }
 if(mask&4){
  uint16_t tmp[]={a.phase,a.inter,a.channel,a.plane,a.lw,a.lh,a.depth,a.qt,a.bt,a.split,a.part,a.legal,
   a.sm,a.mode,a.skip,a.merge,a.affine,a.td,a.mask,a.qp,e.prediction};
  for(int i=0;i<21;i++)out.path[i]=tmp[i];
 }
 if(mask&8){
  out.fr[0]=e.bandL;out.fr[1]=e.bandA;out.fr[2]=e.fillL;out.fr[3]=e.fillA;
  for(int i=0;i<2;i++){
   out.fr[4+i]=e.peaks[i];out.fr[6+i]=e.mean[i];out.fr[8+i]=e.strong[i];out.fr[10+i]=e.highest[i];
  }
  out.fr[12]=uint16_t(e.bandL+e.bandA);out.fr[13]=uint16_t(e.fillL+e.fillA);
  out.fr[14]=uint16_t(e.highest[0]+e.highest[1]);out.fr[15]=uint16_t(e.strong[0]+e.strong[1]);
 }
}
}
