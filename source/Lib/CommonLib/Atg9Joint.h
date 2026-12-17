// S14: one direct row for each dynamic family. Intra corrections condition on CP3.
#pragma once
#include "AtgPath.h"
#include "AtgE4.h"
namespace AtgJoint14 {
inline constexpr int8_t tab14Inter_12_0[]={-1,0,2,0,-2,0,0,0,1,0,3,0,-1,0,1,0,0,0,4,0,-3,0,0,0,3,0,6,0,0,0,1,0,2,0,2,0,-1,0,-3,0,2,0,2,0,-1,0,0,0,5,0,4,0,0,0,-2,0,6,0,5,0,3,0,0,0};
inline constexpr int8_t tab14Inter_12_1[]={2,0,1,0,1,0,0,0,1,0,0,0,0,0,0,0,2,0,0,0,1,0,-1,0,3,0,-1,0,0,0,-2,0,2,0,0,0,-1,0,-1,0,1,0,-1,0,-4,0,-6,0,2,0,0,0,0,0,-2,0,1,0,-1,0,-1,0,0,0};
inline constexpr int8_t tab14Inter_12_2[]={1,0,-1,0,-2,0,1,0,-1,0,2,0,-2,0,1,0,-2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,10,0,0,0,-1,0,-1,0,6,0,-1,0,1,0,-2,0,0,0,-1,0,1,0,0,0,0,0};
inline constexpr int8_t tab14Inter_12_3[]={-3,0,1,0,1,0,0,0,-4,0,0,0,-2,0,1,0,0,0,0,0,-1,0,0,0,-3,0,0,0,1,0,1,0,0,0,3,0,0,0,0,0,2,0,0,0,3,0,1,0,0,0,1,0,0,0,0,0,-4,0,-2,0,0,0,0,0};
inline constexpr int8_t tab14Inter_12_4[]={0,0,0,0,-1,0,0,0,1,0,0,0,1,0,0,0,2,0,0,0,0,0,0,0,-3,0,0,0,-5,0,0,0,0,0,0,0,-1,0,0,0,-1,0,0,0,-1,0,0,0,0,0,0,0,0,0,0,0,-2,0,0,0,-3,0,0,0};
inline constexpr int8_t tab14Inter_12_5[]={2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,3,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,-1,0,0,0,0,0,0,0,-1,0,0,0};
inline constexpr int8_t tab14Inter_13_0[]={0,0,0,8,0,0,-3,4,9,13,-4,5,5,9,-5,3,0,0,-2,6,0,0,-4,2,4,8,-4,2,2,5,-5,0,0,0,0,0,0,0,-1,3,4,6,-6,2,2,5,-7,1,0,0,0,0,0,0,-2,-1,1,4,-6,1,-1,1,-8,-2};
inline constexpr int8_t tab14Inter_13_1[]={0,0,3,0,-2,0,0,0,-7,-10,0,-7,-9,-5,-3,-6,2,0,2,0,0,0,1,0,-1,-7,3,-4,-3,-3,0,-5,0,0,0,0,0,0,0,0,0,-2,2,-2,-1,-1,1,0,0,0,0,0,0,0,0,0,2,0,5,3,1,0,2,2};
inline constexpr int8_t tab14Inter_13_2[]={0,-6,3,-2,-3,-4,-1,-7,-4,-6,-1,-3,-3,0,-2,0,0,-2,2,-1,-1,0,-1,-1,-2,4,1,-1,1,0,0,0,0,1,1,-1,-2,0,-1,0,-5,0,-2,0,-4,0,-1,0,1,0,2,0,1,0,0,0,-3,0,0,0,0,0,-1,0};
inline constexpr int8_t tab14Inter_13_3[]={3,5,-2,1,-1,1,0,0,-3,-1,-5,-3,-1,-3,-2,0,-1,1,-1,0,0,1,0,0,0,1,-2,-1,-1,0,-1,-1,4,3,0,-2,1,-1,1,-1,-1,0,-3,-2,-2,-6,-1,1,-1,0,-1,-2,-1,-1,-3,-2,1,1,0,2,0,0,-2,0};
inline constexpr int8_t tab14Inter_13_4[]={2,-2,1,0,-10,-6,-7,-3,-1,0,1,0,-6,-3,4,-1,0,-1,2,0,-4,-6,0,-3,2,0,3,0,1,-1,4,1,3,0,0,0,-2,-3,0,-1,4,0,0,0,-1,-2,0,-1,2,0,2,0,1,-2,3,0,3,0,1,0,1,0,4,1};
inline constexpr int8_t tab14Inter_13_5[]={0,-1,2,2,2,-1,1,3,0,-2,1,-1,1,-1,2,-1,-3,-6,-3,-1,0,-2,1,0,0,-3,-1,0,0,-2,2,0,1,0,1,1,1,-1,2,0,-1,-3,0,-2,0,-1,1,-1,-3,1,-1,0,0,-1,3,0,1,-1,0,0,1,0,2,0};
inline constexpr int8_t tab14Intra_12_0[]={0,-1,0,-1,0,-1,0,-1,0,0,0,0,0,0,0,-2,0,-2,0,0,0,1,0,0,0,0,0,-3,0,0,0,-1,1,0,-2,0,1,0,-3,2,1,0,-3,0,-2,-2,1,2,-1,2,0,3,0,-1,-1,5,-1,1,-5,1,0,-3,4,5};
inline constexpr int8_t tab14Intra_12_1[]={0,0,-1,0,0,0,-1,0,-1,0,-1,2,1,0,0,0,2,0,1,0,3,0,0,0,-1,0,-1,0,1,0,0,0,-3,0,-1,0,-1,0,-1,0,0,0,-1,0,1,0,1,0,1,0,-2,0,1,0,-1,0,-1,0,-1,0,1,0,-1,0};
inline constexpr int8_t tab14Intra_12_2[]={2,0,5,0,0,0,2,0,1,0,2,0,-3,0,-1,0,-1,0,3,0,-1,0,2,0,-1,0,0,0,-2,0,0,0,1,0,2,0,0,0,2,0,0,0,1,0,0,0,2,0,0,0,2,0,0,0,1,0,0,2,1,-1,0,0,0,0};
inline constexpr int8_t tab14Intra_12_3[]={-2,0,-1,0,1,0,0,0,0,0,0,0,0,0,0,0,-2,0,-1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,-2,0,0,0,0,0,2,0,-1,0,-5,0,-1,0,2,0,1,0,0,0,-1,0,0,1,0,0,-6,1,0,-1};
inline constexpr int8_t tab14Intra_12_4[]={0,0,0,0,1,0,0,1,2,0,-1,0,1,0,0,0,1,0,1,0,3,0,1,0,1,0,-1,0,0,0,1,0,0,0,-1,0,0,0,0,1,3,0,-1,0,0,0,0,0,-1,0,0,0,1,0,1,0,1,0,-2,0,2,0,1,0};
inline constexpr int8_t tab14Intra_12_5[]={3,0,0,0,-1,0,2,0,0,0,-1,0,0,0,-1,2,2,0,1,0,1,0,1,0,0,0,0,0,0,1,0,0,2,0,-1,0,-1,0,0,0,-1,0,-2,0,-1,0,0,0,0,0,0,0,1,0,0,0,0,0,-1,0,-1,0,0,0};
inline constexpr int8_t tab14Intra_13_0[]={2,0,0,0,0,0,0,0,3,1,0,0,0,0,0,0,0,-3,0,0,0,-2,0,0,2,0,0,0,0,1,0,1,0,-1,0,0,0,-3,0,3,1,2,0,0,0,-1,0,2,-1,-2,0,0,0,-4,0,4,0,0,0,0,0,-2,0,3};
inline constexpr int8_t tab14Intra_13_1[]={1,2,3,3,1,3,3,3,0,2,-2,0,1,1,-1,1,-1,1,-1,-1,0,0,0,1,0,2,-2,2,2,2,0,3,-1,1,2,2,-1,0,1,2,0,1,-3,0,0,0,-2,0,-1,2,-1,0,-1,1,-1,0,0,2,-3,0,1,2,-1,1};
inline constexpr int8_t tab14Intra_13_2[]={3,0,0,-1,1,0,0,-2,3,0,0,-2,-1,0,-3,0,0,0,2,0,0,0,2,0,0,0,2,-1,0,0,2,0,0,0,1,0,1,0,0,0,3,0,1,1,4,0,0,0,0,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0};
inline constexpr int8_t tab14Intra_13_3[]={0,-4,1,2,0,0,1,8,-1,-6,-1,0,-1,-2,2,0,0,-4,0,-1,1,0,2,2,-1,-5,0,0,1,-2,1,1,1,-5,1,1,-1,-1,-1,8,-1,-2,-3,-2,0,-2,-2,4,-2,-2,-2,-3,0,0,0,-1,-3,-3,-3,-3,1,-4,-1,0};
inline constexpr int8_t tab14Intra_13_4[]={-2,0,-1,1,-1,1,0,2,0,-2,0,0,0,-1,1,0,-2,-1,0,0,-3,0,0,1,0,-5,-2,-1,-3,-3,-1,-1,1,-1,1,1,0,0,0,0,0,2,-1,2,0,0,0,0,-4,-1,-1,0,0,0,-1,0,1,-2,0,0,-1,-1,-1,0};
inline constexpr int8_t tab14Intra_13_5[]={1,0,0,-2,-2,0,1,-2,-1,3,0,2,-1,0,0,-1,0,0,0,0,0,1,0,-3,0,0,0,0,0,-1,0,0,-1,0,0,-2,0,0,1,0,1,4,0,0,0,0,0,0,2,2,0,0,-2,0,0,0,0,0,0,0,0,0,0,0};
inline constexpr int8_t tab14Center_0_0[]={-17,0,1,0,-6,0,6,0,1,18,22,37,9,19,31,39,-23,0,-15,0,-11,0,4,0,-13,6,1,19,-4,23,16,35,-15,0,1,0,-8,0,5,0,-7,10,6,24,6,14,24,27,-24,0,-14,0,-17,0,1,0,-14,4,-3,23,-10,9,9,23};
inline constexpr int8_t tab14Center_0_1[]={-3,7,-11,-1,12,16,0,9,3,8,-12,-2,7,15,0,4,-10,3,-13,-5,10,15,0,7,-5,10,-10,0,1,15,0,-2,-1,-2,-3,-6,-1,0,0,7,8,18,6,3,-1,0,0,0,-9,-8,-3,-13,-2,0,0,-3,17,6,-6,0,-2,0,0,-3};
inline constexpr int8_t tab14Center_0_2[]={0,0,3,0,5,0,-9,0,-13,0,1,0,-2,0,-11,0,-7,0,-8,-2,0,1,-10,-4,-12,3,-1,0,-4,-2,-6,-1,14,0,0,0,26,0,6,0,2,0,0,0,8,0,-2,0,-5,1,-5,-14,0,8,-15,-3,-13,5,-6,2,-2,1,-6,-1};
inline constexpr int8_t tab14Center_0_3[]={-5,1,-11,0,0,0,0,-6,7,14,-2,2,0,2,0,-1,-9,3,-13,-1,0,4,0,-2,7,9,0,-8,0,6,0,-2,-9,4,-13,1,0,-7,0,-8,2,16,-1,10,0,7,0,7,-9,4,-9,0,0,4,0,7,-5,-2,1,7,0,2,0,-11};
inline constexpr int8_t tab14Center_0_4[]={-10,6,-3,9,-6,-1,2,-3,0,0,-1,5,-4,0,7,-7,-13,2,-2,-4,-8,2,2,2,2,-1,5,9,5,0,17,0,-2,11,2,11,-6,0,10,6,-7,0,-2,9,2,0,12,-2,-12,0,-5,3,-14,0,-7,13,-1,0,4,3,4,-1,-2,-3};
inline constexpr int8_t tab14Center_0_5[]={7,-1,4,-4,3,0,16,-4,-2,2,4,9,-4,-2,10,12,8,-2,2,13,14,1,-3,5,-10,2,-2,9,3,-6,3,5,1,-1,-1,-2,11,1,-3,-6,-4,0,-2,4,-6,-8,3,13,-7,0,-2,2,-7,-1,-11,0,-9,-10,-1,6,-3,-16,0,9};
inline constexpr int8_t tab14Center_1_0[]={9,9,-3,4,-4,-10,4,3,16,-3,-16,2,11,-6,-10,7,0,4,1,-2,-1,-15,0,-3,17,6,-5,7,10,-6,1,-11,5,-8,-9,-4,-10,-9,7,7,10,-1,-4,1,0,2,-4,5,-7,0,0,0,-8,-2,-16,-10,7,0,-1,-4,-1,0,-8,1};
inline constexpr int8_t tab14Center_1_1[]={0,-3,0,0,9,0,0,0,-1,-2,0,0,14,3,0,0,3,7,0,0,11,0,0,0,-5,-11,0,0,-7,0,0,0,-2,-12,0,0,11,0,-3,0,-2,-10,0,0,1,0,-5,0,0,0,0,0,13,-2,-9,0,6,-14,0,0,-4,0,-18,0};
inline constexpr int8_t tab14Center_1_2[]={9,8,6,4,-1,11,-4,9,-8,-1,-1,-3,-3,-6,-15,3,-4,2,2,-2,10,2,1,8,-3,7,5,6,-2,3,-7,3,-4,0,-2,8,3,-2,5,8,-6,0,-5,-1,-11,-3,-15,-3,-3,3,4,3,-4,-5,-10,5,-1,5,2,0,-10,-5,-6,2};
inline constexpr int8_t tab14Center_2_0[]={42,0,36,19,24,9,0,2,22,0,20,4,9,-2,-5,-10,0,0,0,0,0,-6,0,-20,0,0,0,0,0,-16,0,-32,42,0,25,-2,20,-3,4,-12,18,0,12,-9,6,-12,-9,-26,0,0,0,0,0,-20,0,-23,0,0,0,0,0,-26,0,-32};
inline constexpr int8_t tab14Center_2_1[]={11,13,8,-1,15,8,4,-5,-1,-3,-3,-2,-16,-6,-22,-7,20,14,7,9,8,9,-1,-2,-8,2,-6,-2,-5,-3,-5,-14,12,-6,3,-15,14,6,-3,-26,2,0,-7,-8,-8,0,-20,-18,18,8,7,-4,7,10,0,-8,-3,-2,-7,-12,3,-21,-8,-15};
inline constexpr int8_t tab14Center_2_2[]={10,2,-3,-14,2,-8,-9,-10,-6,-19,-14,-13,-20,-12,-18,-5,-1,-14,-14,-28,-4,-10,-21,-11,-8,-16,-24,-20,-9,-4,-2,0,9,1,4,1,-3,-15,-3,-5,1,-4,3,-17,-6,-8,-8,-1,5,-12,-11,-16,-8,-18,-12,-7,-11,-3,-8,-13,6,0,-1,2};
inline constexpr int8_t tab14Center_2_3[]={3,-4,0,0,6,-9,0,0,0,0,0,0,0,0,0,0,-5,-22,0,0,-1,-21,0,0,5,-2,-7,-10,17,3,3,3,-3,-3,0,0,-7,-18,0,0,0,0,0,0,0,0,0,0,-23,-12,0,0,-20,-15,0,0,-4,1,-10,-5,5,-6,-6,7};
inline constexpr int8_t tab14Center_2_4[]={2,-3,-8,4,2,2,0,5,16,1,-3,-5,13,-2,-1,10,30,0,0,-4,7,7,4,18,16,7,2,8,18,3,0,-7,-9,-7,-11,-19,7,4,12,-2,7,0,-11,-8,8,5,0,-5,9,-7,-1,-15,-10,1,-1,-3,21,5,11,-2,-2,6,1,-11};
inline constexpr int8_t tab14Center_2_5[]={5,-19,0,0,12,-8,-4,-14,0,-10,0,-3,3,1,0,-1,11,-2,0,-4,33,5,6,-3,-2,1,0,-14,17,25,18,19,0,-5,0,0,0,4,0,0,0,0,0,0,0,5,0,0,0,-2,0,0,6,10,0,0,0,11,0,0,0,0,0,0};
inline constexpr int8_t tab14Center_3_0[]={5,7,4,2,15,6,11,-3,6,8,4,1,-5,-9,-4,-21,3,1,1,-6,10,6,2,-12,-12,0,-6,-11,2,-12,-24,-28,2,-3,2,-8,12,2,8,-7,-3,-10,2,-10,-1,-7,-8,-23,0,-11,-3,-18,12,-3,3,-13,-5,-9,-9,-17,-2,-20,-4,-7};
inline constexpr int8_t tab14Center_3_1[]={7,6,-8,3,-3,0,9,0,5,8,-5,6,-1,0,2,0,6,16,-10,10,-1,0,-9,0,-1,15,-14,12,-9,0,-20,0,-3,1,-1,0,-1,0,-2,0,0,-4,-1,0,5,0,0,0,2,0,-23,0,-6,1,-5,0,-1,1,4,-3,-5,0,1,0};
inline constexpr int8_t tab14Center_3_2[]={12,-3,10,2,0,0,-4,8,7,0,5,6,-7,-6,2,-2,9,1,-1,-8,1,-2,-3,-12,-1,-2,1,0,-1,-3,-17,-6,9,-9,10,12,5,1,4,3,6,-5,0,-2,-13,-6,-9,-12,3,-1,1,-1,5,1,4,0,6,-9,-6,-5,0,-15,-14,-8};
inline constexpr int8_t tab14Center_3_3[]={1,-3,9,2,-3,3,-6,-6,-21,-7,8,-10,-13,1,-7,1,0,-2,7,-13,-3,2,-7,-3,0,-15,3,-2,-4,-2,-2,0,3,3,5,-7,-1,0,-6,-17,-4,1,6,1,-5,1,-4,0,2,-3,1,-10,0,-1,-11,-24,-3,-11,7,0,-5,1,-11,0};
inline constexpr int8_t tab14Center_3_4[]={-3,1,11,7,10,3,0,-1,1,-4,1,-1,-2,1,2,-1,0,4,8,4,5,2,-3,-1,2,2,7,-1,2,-11,-2,1,-1,-8,7,2,4,2,-8,10,1,-2,6,8,-7,-9,3,6,-3,-2,11,-1,-7,-6,-2,-3,-2,-7,0,-4,-6,-23,-6,-1};
inline constexpr int8_t tab14Center_3_5[]={4,-5,1,-6,1,0,0,3,4,-3,4,2,1,-10,1,10,2,-16,4,8,0,0,0,1,2,-2,6,-4,2,0,0,14,5,-4,0,-13,-3,-3,0,6,0,-3,1,0,1,5,1,14,11,2,1,3,1,0,0,-1,3,-1,-2,3,3,1,1,6};
inline constexpr int8_t tab14Center_10_0[]={5,0,-1,14,-10,-4,-6,9,1,11,7,21,-3,11,5,18,1,3,-4,7,-11,-7,-15,0,-3,6,1,15,-8,5,-4,14,3,8,12,21,-2,-2,2,9,11,10,11,30,0,9,4,9,-5,-2,-8,5,-17,-12,-15,-8,2,17,9,24,-4,11,4,20};
inline constexpr int8_t tab14Center_10_1[]={2,8,-3,-1,-2,6,-5,-2,1,9,-3,6,-3,7,-9,0,12,14,5,4,4,2,-3,-6,-1,0,-11,-16,-10,-16,-15,-14,10,18,9,12,8,13,4,10,1,9,-2,5,-2,9,-8,-2,18,16,-3,9,10,13,-7,-3,-4,-3,-8,-4,-9,-6,-17,-16};
inline constexpr int8_t tab14Center_10_2[]={5,6,0,0,-3,3,0,0,-2,3,2,8,-6,1,-2,0,12,15,0,0,8,11,0,0,0,6,6,14,-3,5,4,7,4,-5,0,0,-13,-5,0,0,-9,-8,-5,-2,-15,-7,-5,2,7,7,0,0,-1,6,0,0,-2,2,1,6,-7,-4,-3,3};
inline constexpr int8_t tab14Center_10_3[]={-4,0,1,0,-9,-2,-19,-9,0,0,0,0,-3,13,-4,0,-1,0,2,0,-2,14,-12,6,0,0,0,0,5,22,4,15,-1,0,4,0,-19,6,-19,-4,0,0,0,0,2,6,-1,2,7,0,5,0,-7,16,-13,5,0,0,0,0,6,14,9,11};
inline constexpr int8_t tab14Center_10_4[]={12,0,4,0,-8,0,-1,0,3,0,4,0,-6,0,1,0,-3,0,-7,4,-6,-3,-11,-28,-4,-2,-8,4,-8,-4,-2,-9,11,0,10,0,0,0,1,0,10,0,6,0,-8,0,0,0,0,0,13,3,-10,0,-1,-14,4,0,3,4,-5,0,5,-10};
inline constexpr int8_t tab14Center_10_5[]={-4,-6,0,0,-3,-5,0,0,-3,5,-14,-8,-2,9,0,1,6,-8,0,0,-2,2,0,0,0,6,6,-1,2,7,-1,4,2,5,0,0,1,-6,0,0,0,0,-7,-5,-3,7,-5,0,10,4,0,0,4,3,0,0,0,16,-3,2,8,13,2,4};
template<class Model> inline int codeInter12(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  [[maybe_unused]] const int X=a.x,Y=a.y,s=a.ptr,last=int(end),endX=p.spectra[0],endY=p.spectra[1];
  [[maybe_unused]] const int px=X-1,py=Y-1,ex=endX-1,ey=endY-1;
  [[maybe_unused]] const int R=px*px+py*py+1,T=ex*ex+ey*ey+1;
  [[maybe_unused]] const int known=a.sub>1&&a.group==1&&a.nz==1;
  [[maybe_unused]] auto bits=[](int v){return int(AtgPath::bucket(unsigned(v)));};
  [[maybe_unused]] auto cap=[](int v){return std::min(255,v);};
  [[maybe_unused]] auto scale=[](int k,int n){return (256*k)>>std::clamp(n-1,0,9);};
  [[maybe_unused]] auto nbits=[](int k){return int(AtgPath::bucket(std::max(0,k)));};
  [[maybe_unused]] const int x0=scale(px,a.lw),y0=scale(py,a.lh),u0=scale(ex,a.lw),v0=scale(ey,a.lh);
  [[maybe_unused]] const int A=1+x0*x0+y0*y0,B=1+u0*u0+v0*v0;
  [[maybe_unused]] const int D=std::abs(x0*v0-u0*y0),radial=x0*u0+y0*v0;
  [[maybe_unused]] const int k=a.kind,mass=p.spectra[2],occ=p.spectra[3],energy=mass-occ;
  [[maybe_unused]] const int n=known?std::min(16,int(a.step)):0;
  [[maybe_unused]] const int U=ex,V=ey;
  [[maybe_unused]] auto ratio=[](int l,int d){return int(std::min(511LL,128LL*l/std::max(1,d)));};
  [[maybe_unused]] const int f1=int(int(c));
  [[maybe_unused]] const int f2=int(int(r));
  [[maybe_unused]] const int f6=int(int(fast.first>>6));
  [[maybe_unused]] const int f7=int(int(fast.second>>6));
  [[maybe_unused]] const int f11=int(int(std::clamp(int(((int(slow.first)-int(slow.second))>=0?(int(slow.first)-int(slow.second))/16:-1-((-1-(int(slow.first)-int(slow.second)))/16)))+1024,0,2048)));
  [[maybe_unused]] const int f19=int(int(a.mask));
  [[maybe_unused]] const int f25=int(int(a.y));
  [[maybe_unused]] const int f29=int(int(a.state));
  [[maybe_unused]] const int f30=int(int(a.group));
  [[maybe_unused]] const int f36=int(int(end));
  [[maybe_unused]] const int f38=int(int(16+bucket(end)-extent));
  [[maybe_unused]] const int f42=int(int((a.x<<6)>>min(10,int(a.lw))));
  [[maybe_unused]] const int f44=int(int(e.prediction));
  [[maybe_unused]] const int f46=int(int(p.token(0)));
  [[maybe_unused]] const int f47=int(int(p.token(1)));
  [[maybe_unused]] const int f54=int(256+endX-X);
  [[maybe_unused]] const int f55=int(256+endY-Y);
  [[maybe_unused]] const int f57=int(std::abs(ex*py-ey*px));
  [[maybe_unused]] const int f64=int(std::max(0,last-s-int(a.step)));
  [[maybe_unused]] const int f71=int(64+bits(last)-bits(s));
  [[maybe_unused]] const int f73=int(known);
  [[maybe_unused]] const int f142=int(energy);
  [[maybe_unused]] const int f159=int(n*occ);
  [[maybe_unused]] const int f175=int(64+std::abs(px-U)-std::abs(py-V));
  [[maybe_unused]] const int f176=int(int(a.nz)*int(a.step));
  return tab14Inter_12_0[(unsigned((f7)>510)<<0) | (unsigned((f19)>9)<<1) | (unsigned((f57)>14)<<2) | (unsigned((f42)>16)<<3) | (unsigned((f64)>2)<<4) | (unsigned((f73)>0)<<5)]+
    tab14Inter_12_1[(unsigned((f7)>510)<<0) | (unsigned((f44)>4)<<1) | (unsigned((f47)>1512)<<2) | (unsigned((f175)>65)<<3) | (unsigned((f6)>306)<<4) | (unsigned((f57)>8)<<5)]+
    tab14Inter_12_2[(unsigned((f7)>510)<<0) | (unsigned((f2)>506)<<1) | (unsigned((f30)>1)<<2) | (unsigned((f176)>18)<<3) | (unsigned((f71)>67)<<4) | (unsigned((f55)>254)<<5)]+
    tab14Inter_12_3[(unsigned((f7)>510)<<0) | (unsigned((f54)>254)<<1) | (unsigned((f1)>209)<<2) | (unsigned((f57)>10)<<3) | (unsigned((f38)>10)<<4) | (unsigned((f25)>6)<<5)]+
    tab14Inter_12_4[(unsigned((f7)>510)<<0) | (unsigned((f2)>509)<<1) | (unsigned((f11)>1110)<<2) | (unsigned((f159)>0)<<3) | (unsigned((f29)>0)<<4) | (unsigned((f1)>185)<<5)]+
    tab14Inter_12_5[(unsigned((f7)>510)<<0) | (unsigned((f2)>510)<<1) | (unsigned((f46)>386)<<2) | (unsigned((f36)>19)<<3) | (unsigned((f142)>0)<<4) | (unsigned((f46)>908)<<5)];
}
template<class Model> inline int codeInter13(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  [[maybe_unused]] const int X=a.x,Y=a.y,s=a.ptr,last=int(end),endX=p.spectra[0],endY=p.spectra[1];
  [[maybe_unused]] const int px=X-1,py=Y-1,ex=endX-1,ey=endY-1;
  [[maybe_unused]] const int R=px*px+py*py+1,T=ex*ex+ey*ey+1;
  [[maybe_unused]] const int known=a.sub>1&&a.group==1&&a.nz==1;
  [[maybe_unused]] auto bits=[](int v){return int(AtgPath::bucket(unsigned(v)));};
  [[maybe_unused]] auto cap=[](int v){return std::min(255,v);};
  [[maybe_unused]] auto scale=[](int k,int n){return (256*k)>>std::clamp(n-1,0,9);};
  [[maybe_unused]] auto nbits=[](int k){return int(AtgPath::bucket(std::max(0,k)));};
  [[maybe_unused]] const int x0=scale(px,a.lw),y0=scale(py,a.lh),u0=scale(ex,a.lw),v0=scale(ey,a.lh);
  [[maybe_unused]] const int A=1+x0*x0+y0*y0,B=1+u0*u0+v0*v0;
  [[maybe_unused]] const int D=std::abs(x0*v0-u0*y0),radial=x0*u0+y0*v0;
  [[maybe_unused]] const int k=a.kind,mass=p.spectra[2],occ=p.spectra[3],energy=mass-occ;
  [[maybe_unused]] const int n=known?std::min(16,int(a.step)):0;
  [[maybe_unused]] const int U=ex,V=ey;
  [[maybe_unused]] auto ratio=[](int l,int d){return int(std::min(511LL,128LL*l/std::max(1,d)));};
  [[maybe_unused]] const int f1=int(int(c));
  [[maybe_unused]] const int f5=int(int(model.getAdaptRateWeight()));
  [[maybe_unused]] const int f6=int(int(fast.first>>6));
  [[maybe_unused]] const int f8=int(int(slow.first>>6));
  [[maybe_unused]] const int f9=int(int(slow.second>>6));
  [[maybe_unused]] const int f13=int(int(a.qp));
  [[maybe_unused]] const int f16=int(int(a.depth));
  [[maybe_unused]] const int f19=int(int(a.mask));
  [[maybe_unused]] const int f22=int(int(a.plane));
  [[maybe_unused]] const int f27=int(int(a.nz));
  [[maybe_unused]] const int f31=int(int(a.ptr));
  [[maybe_unused]] const int f33=int(int(a.x+a.y));
  [[maybe_unused]] const int f38=int(int(16+bucket(end)-extent));
  [[maybe_unused]] const int f40=int(int((64*end)>>extent));
  [[maybe_unused]] const int f42=int(int((a.x<<6)>>min(10,int(a.lw))));
  [[maybe_unused]] const int f44=int(int(e.prediction));
  [[maybe_unused]] const int f45=int(int(previous));
  [[maybe_unused]] const int f47=int(int(p.token(1)));
  [[maybe_unused]] const int f57=int(std::abs(ex*py-ey*px));
  [[maybe_unused]] const int f63=int(last-s);
  [[maybe_unused]] const int f65=int(256+X-Y);
  [[maybe_unused]] const int f69=int((ex>ey)==(px>py));
  [[maybe_unused]] const int f133=int(512+std::abs(px-U)+std::abs(py-V));
  [[maybe_unused]] const int f143=int(64+energy-occ);
  [[maybe_unused]] const int f149=int(64+energy-4*k);
  [[maybe_unused]] const int f175=int(64+std::abs(px-U)-std::abs(py-V));
  return tab14Inter_13_0[(unsigned((f19)>9)<<0) | (unsigned((f44)>4)<<1) | (unsigned((f143)>62)<<2) | (unsigned((f1)>382)<<3) | (unsigned((f42)>2)<<4) | (unsigned((f47)>1282)<<5)]+
    tab14Inter_13_1[(unsigned((f33)>7)<<0) | (unsigned((f63)>8)<<1) | (unsigned((f8)>166)<<2) | (unsigned((f33)>3)<<3) | (unsigned((f149)>59)<<4) | (unsigned((f42)>16)<<5)]+
    tab14Inter_13_2[(unsigned((f22)>1)<<0) | (unsigned((f19)>13)<<1) | (unsigned((f57)>6)<<2) | (unsigned((f6)>406)<<3) | (unsigned((f1)>579)<<4) | (unsigned((f40)>3)<<5)]+
    tab14Inter_13_3[(unsigned((f69)>0)<<0) | (unsigned((f13)>99)<<1) | (unsigned((f38)>9)<<2) | (unsigned((f65)>255)<<3) | (unsigned((f16)>2)<<4) | (unsigned((f175)>64)<<5)]+
    tab14Inter_13_4[(unsigned((f9)>39)<<0) | (unsigned((f45)>252)<<1) | (unsigned((f33)>5)<<2) | (unsigned((f40)>4)<<3) | (unsigned((f5)>4)<<4) | (unsigned((f63)>14)<<5)]+
    tab14Inter_13_5[(unsigned((f8)>258)<<0) | (unsigned((f143)>62)<<1) | (unsigned((f27)>6)<<2) | (unsigned((f31)>1)<<3) | (unsigned((f133)>515)<<4) | (unsigned((f47)>908)<<5)];
}
template<class Model> inline int codeIntra12(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  [[maybe_unused]] const int X=a.x,Y=a.y,s=a.ptr,last=int(end),endX=p.spectra[0],endY=p.spectra[1];
  [[maybe_unused]] const int px=X-1,py=Y-1,ex=endX-1,ey=endY-1;
  [[maybe_unused]] const int R=px*px+py*py+1,T=ex*ex+ey*ey+1;
  [[maybe_unused]] const int known=a.sub>1&&a.group==1&&a.nz==1;
  [[maybe_unused]] auto bits=[](int v){return int(AtgPath::bucket(unsigned(v)));};
  [[maybe_unused]] auto cap=[](int v){return std::min(255,v);};
  [[maybe_unused]] auto scale=[](int k,int n){return (256*k)>>std::clamp(n-1,0,9);};
  [[maybe_unused]] auto nbits=[](int k){return int(AtgPath::bucket(std::max(0,k)));};
  [[maybe_unused]] const int x0=scale(px,a.lw),y0=scale(py,a.lh),u0=scale(ex,a.lw),v0=scale(ey,a.lh);
  [[maybe_unused]] const int A=1+x0*x0+y0*y0,B=1+u0*u0+v0*v0;
  [[maybe_unused]] const int D=std::abs(x0*v0-u0*y0),radial=x0*u0+y0*v0;
  [[maybe_unused]] const int k=a.kind,mass=p.spectra[2],occ=p.spectra[3],energy=mass-occ;
  [[maybe_unused]] const int n=known?std::min(16,int(a.step)):0;
  [[maybe_unused]] const int U=ex,V=ey;
  [[maybe_unused]] auto ratio=[](int l,int d){return int(std::min(511LL,128LL*l/std::max(1,d)));};
  [[maybe_unused]] const int f0=int(int(q));
  [[maybe_unused]] const int f1=int(int(c));
  [[maybe_unused]] const int f3=int(int(q)-int(r)+512);
  [[maybe_unused]] const int f4=int(int(model.getWinSizes()));
  [[maybe_unused]] const int f8=int(int(slow.first>>6));
  [[maybe_unused]] const int f9=int(int(slow.second>>6));
  [[maybe_unused]] const int f26=int(int(a.step));
  [[maybe_unused]] const int f29=int(int(a.state));
  [[maybe_unused]] const int f31=int(int(a.ptr));
  [[maybe_unused]] const int f34=int(int(min(a.x,a.y)));
  [[maybe_unused]] const int f35=int(int(max(a.x,a.y)));
  [[maybe_unused]] const int f40=int(int((64*end)>>extent));
  [[maybe_unused]] const int f42=int(int((a.x<<6)>>min(10,int(a.lw))));
  [[maybe_unused]] const int f43=int(int((a.y<<6)>>min(10,int(a.lh))));
  [[maybe_unused]] const int f44=int(int(e.prediction));
  [[maybe_unused]] const int f47=int(int(p.token(1)));
  [[maybe_unused]] const int f54=int(256+endX-X);
  [[maybe_unused]] const int f55=int(256+endY-Y);
  [[maybe_unused]] const int f57=int(std::abs(ex*py-ey*px));
  [[maybe_unused]] const int f63=int(last-s);
  [[maybe_unused]] const int f64=int(std::max(0,last-s-int(a.step)));
  [[maybe_unused]] const int f133=int(512+std::abs(px-U)+std::abs(py-V));
  [[maybe_unused]] const int f140=int(mass);
  [[maybe_unused]] const int f143=int(64+energy-occ);
  [[maybe_unused]] const int f145=int(64+energy-2*occ);
  [[maybe_unused]] const int f154=int(64+energy-4*int(a.nz));
  [[maybe_unused]] const int f181=int(32+int(nbits(int(a.ptr)))-int(nbits(int(end))));
  return tab14Intra_12_0[(unsigned((f55)>254)<<0) | (unsigned((f34)>1)<<1) | (unsigned((f40)>14)<<2) | (unsigned((f43)>12)<<3) | (unsigned((f145)>62)<<4) | (unsigned((f54)>254)<<5)]+
    tab14Intra_12_1[(unsigned((f9)>510)<<0) | (unsigned((f8)>378)<<1) | (unsigned((f63)>6)<<2) | (unsigned((f47)>732)<<3) | (unsigned((f42)>16)<<4) | (unsigned((f57)>7)<<5)]+
    tab14Intra_12_2[(unsigned((f9)>510)<<0) | (unsigned((f64)>71)<<1) | (unsigned((f57)>18)<<2) | (unsigned((f29)>1)<<3) | (unsigned((f0)>209)<<4) | (unsigned((f1)>181)<<5)]+
    tab14Intra_12_3[(unsigned((f9)>510)<<0) | (unsigned((f44)>4)<<1) | (unsigned((f31)>5)<<2) | (unsigned((f9)>497)<<3) | (unsigned((f181)>31)<<4) | (unsigned((f140)>0)<<5)]+
    tab14Intra_12_4[(unsigned((f9)>510)<<0) | (unsigned((f57)>2)<<1) | (unsigned((f140)>1)<<2) | (unsigned((f133)>517)<<3) | (unsigned((f154)>56)<<4) | (unsigned((f3)>514)<<5)]+
    tab14Intra_12_5[(unsigned((f9)>510)<<0) | (unsigned((f35)>2)<<1) | (unsigned((f26)>1)<<2) | (unsigned((f42)>2)<<3) | (unsigned((f143)>61)<<4) | (unsigned((f4)>88)<<5)];
}
template<class Model> inline int codeIntra13(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  [[maybe_unused]] const int X=a.x,Y=a.y,s=a.ptr,last=int(end),endX=p.spectra[0],endY=p.spectra[1];
  [[maybe_unused]] const int px=X-1,py=Y-1,ex=endX-1,ey=endY-1;
  [[maybe_unused]] const int R=px*px+py*py+1,T=ex*ex+ey*ey+1;
  [[maybe_unused]] const int known=a.sub>1&&a.group==1&&a.nz==1;
  [[maybe_unused]] auto bits=[](int v){return int(AtgPath::bucket(unsigned(v)));};
  [[maybe_unused]] auto cap=[](int v){return std::min(255,v);};
  [[maybe_unused]] auto scale=[](int k,int n){return (256*k)>>std::clamp(n-1,0,9);};
  [[maybe_unused]] auto nbits=[](int k){return int(AtgPath::bucket(std::max(0,k)));};
  [[maybe_unused]] const int x0=scale(px,a.lw),y0=scale(py,a.lh),u0=scale(ex,a.lw),v0=scale(ey,a.lh);
  [[maybe_unused]] const int A=1+x0*x0+y0*y0,B=1+u0*u0+v0*v0;
  [[maybe_unused]] const int D=std::abs(x0*v0-u0*y0),radial=x0*u0+y0*v0;
  [[maybe_unused]] const int k=a.kind,mass=p.spectra[2],occ=p.spectra[3],energy=mass-occ;
  [[maybe_unused]] const int n=known?std::min(16,int(a.step)):0;
  [[maybe_unused]] const int U=ex,V=ey;
  [[maybe_unused]] auto ratio=[](int l,int d){return int(std::min(511LL,128LL*l/std::max(1,d)));};
  [[maybe_unused]] const int f0=int(int(q));
  [[maybe_unused]] const int f1=int(int(c));
  [[maybe_unused]] const int f3=int(int(q)-int(r)+512);
  [[maybe_unused]] const int f6=int(int(fast.first>>6));
  [[maybe_unused]] const int f7=int(int(fast.second>>6));
  [[maybe_unused]] const int f9=int(int(slow.second>>6));
  [[maybe_unused]] const int f14=int(int(a.lw));
  [[maybe_unused]] const int f23=int(int(a.sub));
  [[maybe_unused]] const int f24=int(int(a.x));
  [[maybe_unused]] const int f25=int(int(a.y));
  [[maybe_unused]] const int f26=int(int(a.step));
  [[maybe_unused]] const int f35=int(int(max(a.x,a.y)));
  [[maybe_unused]] const int f36=int(int(end));
  [[maybe_unused]] const int f40=int(int((64*end)>>extent));
  [[maybe_unused]] const int f42=int(int((a.x<<6)>>min(10,int(a.lw))));
  [[maybe_unused]] const int f43=int(int((a.y<<6)>>min(10,int(a.lh))));
  [[maybe_unused]] const int f46=int(int(p.token(0)));
  [[maybe_unused]] const int f47=int(int(p.token(1)));
  [[maybe_unused]] const int f54=int(256+endX-X);
  [[maybe_unused]] const int f56=int(512+endX+endY-X-Y);
  [[maybe_unused]] const int f57=int(std::abs(ex*py-ey*px));
  [[maybe_unused]] const int f63=int(last-s);
  [[maybe_unused]] const int f140=int(mass);
  [[maybe_unused]] const int f142=int(energy);
  [[maybe_unused]] const int f143=int(64+energy-occ);
  [[maybe_unused]] const int f145=int(64+energy-2*occ);
  [[maybe_unused]] const int f148=int(64+energy-2*k);
  [[maybe_unused]] const int f149=int(64+energy-4*k);
  [[maybe_unused]] const int f164=int((q+1)*k);
  return tab14Intra_13_0[(unsigned((f143)>62)<<0) | (unsigned((f142)>11)<<1) | (unsigned((f142)>5)<<2) | (unsigned((f42)>16)<<3) | (unsigned((f57)>3)<<4) | (unsigned((f6)>154)<<5)]+
    tab14Intra_13_1[(unsigned((f63)>14)<<0) | (unsigned((f24)>1)<<1) | (unsigned((f40)>5)<<2) | (unsigned((f47)>861)<<3) | (unsigned((f57)>0)<<4) | (unsigned((f164)>314)<<5)]+
    tab14Intra_13_2[(unsigned((f0)>412)<<0) | (unsigned((f9)>36)<<1) | (unsigned((f46)>1295)<<2) | (unsigned((f35)>2)<<3) | (unsigned((f148)>68)<<4) | (unsigned((f43)>24)<<5)]+
    tab14Intra_13_3[(unsigned((f23)>2)<<0) | (unsigned((f42)>12)<<1) | (unsigned((f56)>519)<<2) | (unsigned((f57)>9)<<3) | (unsigned((f25)>1)<<4) | (unsigned((f3)>556)<<5)]+
    tab14Intra_13_4[(unsigned((f149)>50)<<0) | (unsigned((f56)>513)<<1) | (unsigned((f145)>60)<<2) | (unsigned((f36)>32)<<3) | (unsigned((f7)>95)<<4) | (unsigned((f140)>3)<<5)]+
    tab14Intra_13_5[(unsigned((f54)>254)<<0) | (unsigned((f6)>461)<<1) | (unsigned((f42)>4)<<2) | (unsigned((f14)>6)<<3) | (unsigned((f26)>13)<<4) | (unsigned((f1)>587)<<5)];
}
template<class Model> inline int codeCenter0(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  return tab14Center_0_0[(unsigned((p.texture9[75])>32)<<0) | (unsigned((p.texture9[91])>29)<<1) | (unsigned((1024+int(fast.second>>6)-int(m))>1015)<<2) | (unsigned((p.texture9[75])>31)<<3) | (unsigned((a.bt)>0)<<4) | (unsigned((m)>164)<<5)]+
    tab14Center_0_1[(unsigned((p.texture9[91])>27)<<0) | (unsigned((p.texture9[89])>6)<<1) | (unsigned((p.texture9[75])>33)<<2) | (unsigned((1024+int(fast.second>>6)-int(m))>1051)<<3) | (unsigned((a.split)>2)<<4) | (unsigned((a.depth)>4)<<5)]+
    tab14Center_0_2[(unsigned((max(e.mean[0],e.mean[1]))>11)<<0) | (unsigned((std::clamp(int(int(m)-int(r))+1024,0,2048))>1100)<<1) | (unsigned((p.texture9[75])>30)<<2) | (unsigned((a.qp)>97)<<3) | (unsigned((e.mean[0]+e.mean[1])>0)<<4) | (unsigned((a.left)>2)<<5)]+
    tab14Center_0_3[(unsigned((model.getAdaptRateOffset(0))>104)<<0) | (unsigned((std::clamp(int(((int(fast.first)-int(fast.second))>=0?(int(fast.first)-int(fast.second))/16:-1-((-1-(int(fast.first)-int(fast.second)))/16)))+1024,0,2048))>1040)<<1) | (unsigned((model.getAdaptRateOffset(1))>139)<<2) | (unsigned((p.texture9[91])>30)<<3) | (unsigned((e.peaks[0])>3)<<4) | (unsigned((a.aw0+a.ah0)>8)<<5)]+
    tab14Center_0_4[(unsigned((p.token(1))>2612)<<0) | (unsigned((10+a.lw-a.lw0)>8)<<1) | (unsigned((1024+int(fast.second>>6)-int(m))>1079)<<2) | (unsigned((e.highest[1])>3)<<3) | (unsigned((20+a.lw+a.lh-a.aw0-a.ah0)>20)<<4) | (unsigned((e.highest[0])>3)<<5)]+
    tab14Center_0_5[(unsigned((p.token(3))>2607)<<0) | (unsigned((model.getAdaptRateOffset(1))>134)<<1) | (unsigned((p.texture9[75])>32)<<2) | (unsigned((std::clamp(int(int(m)-int(r))+1024,0,2048))>982)<<3) | (unsigned((a.qp)>90)<<4) | (unsigned((min(e.mean[0],e.mean[1]))>0)<<5)];
}
template<class Model> inline int codeCenter1(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  return tab14Center_1_0[(unsigned((e.offset[1])>1)<<0) | (unsigned((model.getWinSizes())>56)<<1) | (unsigned((e.cover[1])>5)<<2) | (unsigned((e.highest[1])>5)<<3) | (unsigned((p.token(2))>47)<<4) | (unsigned((fast.first>>6)>434)<<5)]+
    tab14Center_1_1[(unsigned((e.pieces[0])>2)<<0) | (unsigned((r)>449)<<1) | (unsigned((model.getAdaptRateOffset(0))>148)<<2) | (unsigned((e.bandA)>0)<<3) | (unsigned((a.lw0)>4)<<4) | (unsigned((fast.second>>6)>354)<<5)]+
    tab14Center_1_2[(unsigned((a.left)>5)<<0) | (unsigned((a.lh0)>4)<<1) | (unsigned((e.above)>4)<<2) | (unsigned((p.texture9[75])>32)<<3) | (unsigned((p.token(1))>11)<<4) | (unsigned((std::clamp(int(((int(slow.first)-int(slow.second))>=0?(int(slow.first)-int(slow.second))/16:-1-((-1-(int(slow.first)-int(slow.second)))/16)))+1024,0,2048))>1073)<<5)];
}
template<class Model> inline int codeCenter2(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  return tab14Center_2_0[(unsigned((p.texture9[91])>26)<<0) | (unsigned((p.texture9[75])>31)<<1) | (unsigned((p.texture9[89])>0)<<2) | (unsigned((r)>91)<<3) | (unsigned((p.texture9[91])>28)<<4) | (unsigned((a.lw+a.lh)>8)<<5)]+
    tab14Center_2_1[(unsigned((p.texture9[91])>27)<<0) | (unsigned((20+a.lw+a.lh-a.lw0-a.lh0)>17)<<1) | (unsigned((std::clamp(int(((int(slow.first)-int(slow.second))>=0?(int(slow.first)-int(slow.second))/16:-1-((-1-(int(slow.first)-int(slow.second)))/16)))+1024,0,2048))>970)<<2) | (unsigned((fast.second>>6)>383)<<3) | (unsigned((a.qp)>90)<<4) | (unsigned((p.texture9[75])>30)<<5)]+
    tab14Center_2_2[(unsigned((e.above)>2)<<0) | (unsigned((e.highest[0])>4)<<1) | (unsigned((m)>180)<<2) | (unsigned((a.left)>5)<<3) | (unsigned((e.highest[1])>4)<<4) | (unsigned((p.token(2))>289)<<5)]+
    tab14Center_2_3[(unsigned((p.texture9[91])>29)<<0) | (unsigned((a.qp)>99)<<1) | (unsigned((1024+int(fast.second>>6)-int(m))>1059)<<2) | (unsigned((a.qp)>97)<<3) | (unsigned((a.qp)>92)<<4) | (unsigned((p.texture9[75])>32)<<5)]+
    tab14Center_2_4[(unsigned((20+a.lw+a.lh-a.aw0-a.ah0)>17)<<0) | (unsigned((e.left)>2)<<1) | (unsigned((e.xclass)>2)<<2) | (unsigned((e.offset[0])>1)<<3) | (unsigned((a.col)>6)<<4) | (unsigned((e.mean[0])>5)<<5)]+
    tab14Center_2_5[(unsigned((m)>39)<<0) | (unsigned((min(e.mean[0],e.mean[1]))>4)<<1) | (unsigned((e.bandL)>0)<<2) | (unsigned((e.thin[0])>1)<<3) | (unsigned((e.bandA)>0)<<4) | (unsigned((e.thin[1])>5)<<5)];
}
template<class Model> inline int codeCenter3(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  return tab14Center_3_0[(unsigned((p.texture9[75])>31)<<0) | (unsigned((p.texture9[89])>4)<<1) | (unsigned((slow.second>>6)>372)<<2) | (unsigned((a.above)>5)<<3) | (unsigned((std::clamp(int(((int(slow.first)-int(slow.second))>=0?(int(slow.first)-int(slow.second))/16:-1-((-1-(int(slow.first)-int(slow.second)))/16)))+1024,0,2048))>1161)<<4) | (unsigned((a.lw+a.lh)>8)<<5)]+
    tab14Center_3_1[(unsigned((p.texture9[74])>10)<<0) | (unsigned((r)>467)<<1) | (unsigned((p.texture9[89])>10)<<2) | (unsigned((p.token(2))>10)<<3) | (unsigned((a.lw+a.lh)>7)<<4) | (unsigned((a.qp)>97)<<5)]+
    tab14Center_3_2[(unsigned((e.mean[1])>6)<<0) | (unsigned((std::clamp(int(int(m)-int(r))+1024,0,2048))>998)<<1) | (unsigned((a.left)>5)<<2) | (unsigned((r)>341)<<3) | (unsigned((p.token(1))>57)<<4) | (unsigned((p.texture9[75])>30)<<5)]+
    tab14Center_3_3[(unsigned((a.qp)>99)<<0) | (unsigned((model.getAdaptRateOffset(0))>147)<<1) | (unsigned((p.texture9[75])>32)<<2) | (unsigned((m)>448)<<3) | (unsigned((e.mean[0]+e.mean[1])>6)<<4) | (unsigned((20+a.lw+a.lh-a.aw0-a.ah0)>19)<<5)]+
    tab14Center_3_4[(unsigned((e.left)>2)<<0) | (unsigned((e.mean[1])>12)<<1) | (unsigned((e.above)>4)<<2) | (unsigned((1024+int(fast.second>>6)-int(m))>1001)<<3) | (unsigned((a.lw+a.lh)>8)<<4) | (unsigned((c)>28)<<5)]+
    tab14Center_3_5[(unsigned((std::clamp(int(((int(slow.first)-int(slow.second))>=0?(int(slow.first)-int(slow.second))/16:-1-((-1-(int(slow.first)-int(slow.second)))/16)))+1024,0,2048))>605)<<0) | (unsigned((1024+int(fast.first>>6)-int(m))>1011)<<1) | (unsigned((p.texture9[74])>13)<<2) | (unsigned((a.above)>1)<<3) | (unsigned((a.aw0+a.ah0)>9)<<4) | (unsigned((e.offset[0])>1)<<5)];
}
template<class Model> inline int codeCenter10(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
  using std::min;
  using std::max;
  using AtgPath::bucket;
  [[maybe_unused]] const unsigned q=m;
  [[maybe_unused]] const auto fast=model.getStateUsed();
  [[maybe_unused]] const auto slow=model.getState();
  [[maybe_unused]] const unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
  [[maybe_unused]] const unsigned extent=min(15u,unsigned(a.lw+a.lh));
  return tab14Center_10_0[(unsigned((p.texture9[91])>29)<<0) | (unsigned((p.texture9[75])>31)<<1) | (unsigned((e.bandL)>0)<<2) | (unsigned((model.getWinSizes())>39)<<3) | (unsigned((m)>184)<<4) | (unsigned((a.mask)>9)<<5)]+
    tab14Center_10_1[(unsigned((p.texture9[91])>30)<<0) | (unsigned((model.getAdaptRateWeight())>11)<<1) | (unsigned((std::clamp(int(((int(slow.first)-int(slow.second))>=0?(int(slow.first)-int(slow.second))/16:-1-((-1-(int(slow.first)-int(slow.second)))/16)))+1024,0,2048))>938)<<2) | (unsigned((e.bandA)>0)<<3) | (unsigned((a.plane)>1)<<4) | (unsigned((e.am)>7)<<5)]+
    tab14Center_10_2[(unsigned((p.texture9[75])>32)<<0) | (unsigned((10+a.lw-a.lh)>10)<<1) | (unsigned((a.col)>6)<<2) | (unsigned((model.getAdaptRateOffset(0))>101)<<3) | (unsigned((p.texture9[91])>27)<<4) | (unsigned((p.texture9[89])>6)<<5)]+
    tab14Center_10_3[(unsigned((a.ypos)>20)<<0) | (unsigned((e.mean[1])>9)<<1) | (unsigned((a.plane)>1)<<2) | (unsigned((a.plane)>2)<<3) | (unsigned((1024+int(fast.second>>6)-int(m))>1003)<<4) | (unsigned((a.mask)>13)<<5)]+
    tab14Center_10_4[(unsigned((e.hy)>4)<<0) | (unsigned((10+a.lh-a.ah0)>8)<<1) | (unsigned((p.texture9[91])>21)<<2) | (unsigned((e.mx)>3)<<3) | (unsigned((e.hy)>1)<<4) | (unsigned((e.my)>5)<<5)]+
    tab14Center_10_5[(unsigned((e.lm)>7)<<0) | (unsigned((e.bandL)>0)<<1) | (unsigned((10+a.lw-a.lw0)>8)<<2) | (unsigned((a.left)>2)<<3) | (unsigned((a.affine)>1)<<4) | (unsigned((e.thin[1])>1)<<5)];
}
template<class Model>
inline unsigned center(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  int s;
  switch (g) {
    case 0: s=codeCenter0(p,c,r,m,previous,model);break;
    case 1: s=codeCenter1(p,c,r,m,previous,model);break;
    case 2: s=codeCenter2(p,c,r,m,previous,model);break;
    case 3: s=codeCenter3(p,c,r,m,previous,model);break;
    case 10: s=codeCenter10(p,c,r,m,previous,model);break;
    default: return m;
  }
  const int d=(23*s+(s<0?-32:32))/64;
  return AtgE4::odds[(48+std::clamp(d,-48,48))*512+m];
}
template<class Model>
inline unsigned intra(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  const int d=(g==12 ? codeIntra12(p,c,r,m,previous,model) : codeIntra13(p,c,r,m,previous,model));
  return AtgE4::odds[(48+std::clamp(d,-48,48))*512+m];
}
template<class Model>
inline unsigned inter(AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned previous,const Model&model)
{
  if(p.mode==39 || p.mode==44 || p.mode==49)return r;
  int step=AtgE4::delta(c,p.history,4);
  if(p.mode==37 || p.mode==41 || (p.mode>=42 && p.mode!=44 && p.mode!=49)){
    step+=g==12 ? codeInter12(p,c,r,r,previous,model) : codeInter13(p,c,r,r,previous,model);
    p.pending14=step;
    step=p.joint14[g-12].output(step);
  }
  return AtgE4::odds[(48+step)*512+r];
}
} // namespace AtgJoint14
