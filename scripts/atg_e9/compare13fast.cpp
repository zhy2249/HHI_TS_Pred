#include "scale3.hpp"
// Integer replay for projected response tables. Each candidate has a separate arithmetic path.
#include "spatial.hpp"
#include "hazard13.hpp"
struct Term{
 int depth=0,f[6]{},t[6]{},val[64]{};
 int address(const Record&x,const More&a)const{
   int k=0;for(int j=0;j<depth;j++)k|=((f[j]<235?x.u[f[j]]:a.u[f[j]-235])>t[j])<<j;return k;
 }
};
// S13. Output is a correction to the effective row. No feedback of the corrected row.

#include "AtgPath.h"
#include "AtgE4.h"
namespace Cross13 {
inline constexpr int8_t A13_12_0[]={-5,0,2,11,-9,0,2,1,-6,1,1,19,-1,0,8,7,-6,-5,0,-7,-3,0,-19,0,-7,-1,-5,-5,-3,1,-3,2,1,4,1,20,0,1,2,12,-3,5,-2,22,1,1,5,12,0,-4,0,-6,-2,0,0,1,-3,-2,0,4,3,0,5,1};
inline constexpr int8_t A13_12_1[]={3,0,-1,0,12,0,2,0,2,0,-4,0,3,0,-4,0,1,25,1,17,8,-3,-1,1,-2,5,-1,5,1,3,-4,0,0,0,-3,0,4,0,2,0,-3,0,-10,0,2,0,-3,0,1,13,0,11,3,-4,0,2,-3,5,-3,-10,1,-2,-2,-4};
inline constexpr int8_t A13_12_2[]={-3,0,9,0,-1,0,17,0,-1,21,0,0,1,-3,0,0,4,0,42,0,-1,0,18,0,0,0,0,0,-1,1,0,0,-3,0,3,0,-2,0,-1,0,0,16,0,0,1,-9,0,0,1,0,12,0,-6,0,-6,0,-1,7,0,0,-2,-5,0,0};
inline constexpr int8_t A13_12_3[]={0,5,0,-2,3,0,-11,0,2,1,-2,0,2,0,0,0,1,-17,-2,2,2,0,-9,0,-6,0,-9,0,-3,0,3,0,0,22,-3,2,17,0,4,0,4,11,3,1,16,0,8,0,-2,-1,-4,1,2,0,-9,0,1,1,2,1,-6,0,-8,0};
inline constexpr int8_t A13_12_4[]={5,0,0,8,0,0,0,0,-12,0,-3,1,0,0,0,0,1,0,-1,14,-1,0,-6,0,0,1,-2,-2,4,0,-2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1,-2,-3,0,0,1,-4,0,-2,4,6,0,3,0};
inline constexpr int8_t A13_12_5[]={0,0,3,5,-2,0,-5,3,2,6,4,9,4,2,0,1,0,0,0,-2,-1,0,-4,-8,-1,-2,6,-1,-4,-2,2,-1,4,0,7,1,1,0,-3,0,-2,1,2,5,0,0,-1,2,5,0,10,1,2,0,0,-1,2,-4,6,-1,2,-2,2,8};
inline constexpr int8_t A13_13_0[]={4,0,2,-2,-2,-2,-4,-4,17,2,8,2,5,0,2,0,6,1,1,-2,5,0,-1,-5,0,2,-1,-2,1,-2,0,-3,8,-1,2,-2,2,-4,-5,-9,1,-1,6,-2,10,2,4,-1,3,-4,0,-10,1,-5,-3,-10,5,2,-7,-1,5,-2,2,-5};
inline constexpr int8_t A13_13_1[]={-12,-1,-7,0,1,-3,-3,-5,0,0,0,0,-1,-4,-4,-2,-7,2,-9,-1,-2,-5,-9,-5,-5,1,-5,-3,1,-2,-1,-3,-5,-2,3,-2,2,-3,-5,-6,0,0,0,0,-1,1,-1,0,-5,-1,-11,-4,0,-7,-6,-10,-2,-1,-8,-3,3,-1,-1,-2};
inline constexpr int8_t A13_13_2[]={3,0,3,0,1,-1,0,-1,19,0,4,0,0,0,1,-2,1,0,3,0,-1,-1,1,-1,7,0,3,0,-1,-4,-2,-14,4,-1,-1,0,1,-1,-1,-2,16,1,2,0,5,0,-1,-2,1,-1,-2,0,-2,-3,-2,-3,7,0,-1,0,0,-11,-3,-12};
inline constexpr int8_t A13_13_3[]={6,0,0,0,4,1,0,0,1,-4,-13,-18,10,3,-4,-4,4,-1,0,0,7,1,0,0,1,-6,-6,-7,7,1,3,-9,-1,8,0,0,8,16,0,0,5,-7,-8,-7,9,4,-4,-6,-5,-4,0,0,6,3,-1,-2,-8,-12,-5,0,5,0,-1,-4};
inline constexpr int8_t A13_13_4[]={2,-3,-3,2,6,-7,0,0,0,-3,-6,-6,2,-2,-2,-4,0,-1,0,12,1,-3,-3,2,0,-3,-6,-8,2,-3,-2,-5,9,5,-5,-2,13,4,0,0,1,-4,-5,-1,8,-3,-3,1,-5,1,-3,-2,-2,-1,3,2,-4,-10,1,-4,1,-8,12,0};
inline constexpr int8_t A13_13_5[]={1,0,0,0,12,3,0,-8,0,1,7,-8,1,4,-6,-9,1,8,0,0,5,0,-5,0,2,0,-6,1,1,-1,-5,0,0,-2,0,0,5,2,0,-11,0,-3,-3,-18,-1,-4,-11,-12,1,-2,0,0,1,0,-5,-14,-1,0,-3,2,-2,-5,-9,0};
inline constexpr int8_t B13_12_0[]={0,0,-2,0,0,0,-8,0,0,0,-7,0,0,0,-4,0,0,0,-1,4,0,0,0,1,0,0,-4,1,0,0,3,0,-5,1,5,5,-5,0,5,1,-6,0,3,5,-4,0,11,1,-3,-3,1,16,0,1,2,12,-6,3,-2,23,2,2,4,15};
inline constexpr int8_t B13_12_1[]={1,12,-4,-7,6,-4,2,-3,0,5,-8,1,4,4,-1,-1,-3,12,-3,-11,1,0,1,-1,-4,0,-8,1,-1,1,-5,-3,1,21,-4,-1,2,-1,5,0,-2,3,-1,0,0,-7,3,0,1,20,2,2,-1,1,2,0,-1,0,-2,-4,-3,1,-2,0};
inline constexpr int8_t B13_12_2[]={1,0,35,0,-4,0,14,0,-2,0,0,0,-3,0,0,0,12,0,0,0,10,0,2,0,1,0,0,0,2,0,0,0,1,0,7,0,0,0,15,0,0,14,0,0,-1,-14,0,0,5,0,0,0,3,0,0,0,-1,14,0,0,2,-4,0,0};
inline constexpr int8_t B13_12_3[]={3,0,0,0,-1,17,-1,2,16,0,7,0,-5,0,-1,0,3,0,-1,0,3,1,-1,-1,5,0,-9,0,3,0,-3,0,-1,0,4,0,-7,0,-3,-2,1,0,7,0,1,0,1,0,2,0,4,0,0,0,2,1,0,0,1,0,0,0,-3,0};
inline constexpr int8_t B13_12_4[]={0,0,0,0,5,0,-3,0,7,6,0,0,-11,-10,0,0,-4,0,6,0,-10,0,-2,0,12,7,6,2,-1,-2,-3,0,-1,0,2,0,0,-1,-4,0,8,11,2,1,-5,-16,-7,0,0,0,5,0,-1,0,1,0,23,20,9,6,7,4,1,4};
inline constexpr int8_t B13_12_5[]={2,0,2,13,4,4,-1,16,0,-1,-3,2,3,1,1,4,-4,0,-4,1,2,0,1,3,-10,0,-10,0,-6,0,2,0,1,-3,0,10,2,-2,-1,-6,-1,-7,-5,2,2,-5,2,2,3,-2,-1,0,-2,2,-3,0,0,1,-5,0,3,1,4,-1};
inline constexpr int8_t B13_13_0[]={3,6,1,0,0,0,0,0,-4,4,0,0,0,0,0,0,0,2,9,0,-7,-2,7,0,-2,0,13,0,-7,-3,5,0,1,4,0,0,0,0,0,0,-2,-1,0,0,0,0,0,0,-1,-1,11,0,-7,0,1,0,-4,-4,9,0,-9,-1,4,0};
inline constexpr int8_t B13_13_1[]={1,1,-5,-1,-6,-2,-9,10,0,2,-3,1,2,7,8,5,0,-2,-4,0,-6,2,-11,2,-1,5,-2,6,0,5,5,5,1,2,-7,-4,-8,5,-17,2,1,4,-1,0,-4,7,-1,1,-3,0,-8,-5,-19,-6,-13,-5,-2,6,-1,1,-8,1,-8,0};
inline constexpr int8_t B13_13_2[]={1,0,0,0,6,2,2,-3,2,-7,0,-17,-3,-6,-2,-13,2,0,0,0,5,0,-3,-8,-4,-7,-3,-1,-7,-11,-7,2,1,0,0,0,9,0,5,-4,1,1,-1,-5,2,-8,-1,-14,-2,0,-2,0,4,-3,-1,-9,-5,-6,-7,5,-6,-9,-4,-9};
inline constexpr int8_t B13_13_3[]={-9,-10,0,11,-1,-4,0,0,4,-2,0,4,6,0,0,0,8,-2,0,1,2,-2,0,0,9,2,0,5,6,4,0,0,-5,-7,0,0,3,-9,0,0,-4,-8,0,0,4,-4,0,0,2,-10,0,0,3,-3,0,0,0,0,0,5,6,3,0,0};
inline constexpr int8_t B13_13_4[]={1,0,16,3,2,0,4,-1,3,4,14,2,-5,-3,0,-5,1,0,2,1,2,1,5,-9,0,-4,3,-2,1,-1,1,-7,1,-2,15,0,0,-3,6,-1,3,0,13,-2,-4,-6,-4,-8,-1,0,8,-2,1,2,7,-2,3,1,11,3,1,0,0,-3};
inline constexpr int8_t B13_13_5[]={-1,-1,0,-1,-3,6,-7,4,1,0,2,-4,-1,14,0,-7,-4,-9,-1,-3,-12,4,-3,-4,3,3,2,-2,4,6,-6,9,0,-3,2,-3,-7,-6,-4,-1,1,-3,2,-3,-4,3,0,-1,-5,-5,1,-5,-8,-3,0,-1,0,-5,4,-3,-4,-9,-1,-7};
inline constexpr int8_t C13_12_0[]={3,0,0,20,-3,-5,0,1,2,0,0,1,-6,0,4,-4,2,2,0,12,-7,-4,-1,0,-3,0,-3,2,3,0,4,5,0,0,2,6,2,0,6,0,0,0,-3,0,-2,0,10,0,0,0,2,1,-9,0,0,-3,0,0,-6,0,11,0,9,0};
inline constexpr int8_t C13_12_1[]={2,1,-3,0,-1,0,-1,0,2,0,-1,0,5,0,3,0,-1,10,-4,4,-1,12,-3,10,-2,-4,-3,-7,-1,10,0,6,4,0,-7,0,1,0,3,0,2,0,-5,0,1,0,3,0,-1,2,0,2,0,0,-1,2,-3,3,-3,-2,8,1,8,2};
inline constexpr int8_t C13_12_2[]={0,13,1,8,3,-3,0,-4,0,0,1,3,1,0,0,0,8,2,0,2,7,1,1,-1,0,0,-3,0,-1,0,-9,0,0,11,-1,6,1,1,-3,-10,0,0,-2,0,-2,0,-11,1,1,1,2,1,8,1,2,-2,0,0,-2,0,1,0,-8,0};
inline constexpr int8_t C13_12_3[]={2,0,9,0,-1,0,4,0,2,0,3,0,-1,0,1,0,-1,0,3,0,-9,0,-4,0,2,0,-1,0,-3,0,-5,0,-1,7,3,0,-3,2,1,3,0,14,-1,-3,-1,-4,-2,-7,-1,-4,2,-3,-7,1,-3,0,1,6,-1,1,1,-3,-3,0};
inline constexpr int8_t C13_12_4[]={5,0,5,-4,0,15,3,-3,-1,-5,1,-11,0,-4,1,4,-1,0,-1,0,0,0,0,0,0,4,0,0,0,0,0,-1,4,1,18,-1,0,4,3,-2,-3,0,-1,0,0,-2,8,0,0,-9,2,0,0,0,1,-2,-2,-2,-3,0,0,0,4,-2};
inline constexpr int8_t C13_12_5[]={0,-5,1,-3,2,-1,-5,0,-1,-3,0,1,-6,-3,3,0,2,4,7,0,-2,0,-1,0,0,-1,7,1,-6,0,2,0,-1,-3,-11,-3,-2,0,11,0,7,-1,-2,2,0,1,9,0,0,-1,-8,0,0,0,17,0,-2,-1,1,0,1,0,0,0};
inline constexpr int8_t C13_13_0[]={-1,1,0,0,-6,0,7,0,3,4,0,0,-12,0,-1,0,-4,-1,0,0,-11,0,3,0,1,3,0,0,-5,0,-2,0,0,5,0,0,-6,0,8,0,1,6,0,0,-3,0,-2,0,-3,2,0,0,-6,0,9,0,1,4,0,0,-4,0,7,0};
inline constexpr int8_t C13_13_1[]={2,0,1,11,0,-5,0,4,-1,-4,0,7,0,-2,0,2,3,0,0,1,0,0,0,2,1,1,0,1,0,-3,0,-1,-4,-3,0,4,0,-7,0,3,-7,-4,0,3,0,-5,0,5,5,1,0,12,0,-2,0,2,0,-1,0,9,0,-6,0,3};
inline constexpr int8_t C13_13_2[]={3,2,1,-5,2,3,0,-4,3,-5,-1,-9,-2,-6,-2,-6,0,1,-3,-3,1,-1,-3,2,1,-6,0,-6,-2,2,-3,-2,4,2,2,-2,3,1,2,-6,9,-2,1,-4,-2,-6,-1,-15,2,-1,-5,-2,-4,2,-8,-2,5,-3,2,2,-5,-5,-2,1};
inline constexpr int8_t C13_13_3[]={-1,3,-6,6,-2,3,0,15,0,-3,0,0,0,-3,0,2,1,-5,0,-1,-1,3,0,-2,0,-3,0,-2,0,-1,0,1,5,1,4,-1,1,3,0,1,-1,-3,0,-1,-2,-2,0,1,1,-5,-4,-3,0,1,0,-4,2,0,0,0,3,1,0,1};
inline constexpr int8_t C13_13_4[]={2,-4,13,1,3,-1,7,-1,7,0,14,1,17,2,11,-1,-2,3,3,0,6,6,2,-1,13,0,1,-3,7,1,-1,-5,6,-8,8,0,-5,-10,-5,-6,8,0,8,0,2,0,3,-2,5,3,6,0,-5,6,-6,-2,12,1,1,-1,13,3,0,-4};
inline constexpr int8_t C13_13_5[]={-1,0,4,1,-2,0,2,-5,-1,0,-2,-6,-8,0,-4,-9,1,0,2,4,-4,-2,-4,-2,-8,0,0,-2,-6,-4,0,-1,-1,2,13,10,-1,1,-2,-6,0,-1,3,-5,-2,-2,3,-8,-5,2,5,5,-4,-1,2,-10,-8,0,1,-7,-12,-1,-1,2};
inline constexpr int8_t D13_12_0[]={3,0,10,0,-8,0,6,0,15,0,6,0,26,0,20,0,-1,28,6,18,-3,8,3,4,3,0,4,0,11,0,14,0,1,0,7,0,-10,0,-8,0,15,0,15,0,5,0,-4,0,2,1,3,1,-3,-1,-1,2,14,0,10,0,5,0,-5,0};
inline constexpr int8_t D13_12_1[]={0,5,2,21,-6,0,1,2,5,0,12,1,-4,0,14,0,-5,0,3,0,0,0,-2,0,3,0,8,0,0,0,-21,0,-5,7,-1,19,-11,1,-1,2,-3,0,8,2,-14,0,1,0,-1,3,0,8,-2,-1,-3,0,-8,0,0,2,-10,0,-7,0};
inline constexpr int8_t D13_12_2[]={4,0,3,17,2,3,-4,7,10,0,-2,4,-1,2,-2,3,5,0,-1,5,1,4,-3,1,8,0,-3,3,2,3,3,5,4,0,3,3,3,1,-9,2,11,0,-1,0,2,0,-3,0,4,0,3,3,5,3,-4,4,3,0,6,1,5,3,-1,4};
inline constexpr int8_t D13_12_3[]={3,0,0,0,7,0,0,0,-3,0,0,0,6,0,0,0,-1,0,0,0,1,0,0,0,-5,0,0,0,2,0,0,0,-1,0,16,16,1,0,8,10,-3,0,13,10,4,0,6,3,-1,0,18,10,-1,0,10,4,2,0,1,0,1,0,0,0};
inline constexpr int8_t D13_12_4[]={2,7,-1,0,-8,0,4,0,-2,2,-1,0,-8,0,-1,0,1,11,5,0,-1,0,3,0,-2,1,4,1,-4,0,0,0,1,12,5,0,3,0,12,0,1,0,4,1,1,0,0,0,-1,11,8,1,-7,0,3,-2,-2,0,4,-4,-7,0,-3,1};
inline constexpr int8_t D13_12_5[]={9,0,0,0,0,0,0,0,-1,0,3,2,-3,0,0,0,-5,0,0,0,3,0,0,0,-8,0,2,1,0,0,0,0,0,0,0,0,-4,0,0,0,1,0,14,8,0,0,4,4,5,0,0,0,4,0,0,0,1,0,13,8,0,0,15,10};
inline constexpr int8_t D13_13_0[]={2,12,0,7,2,10,2,2,6,10,0,2,3,7,-2,-3,17,18,-1,7,1,2,-5,-2,5,9,-4,0,-6,-3,-10,-6,-5,7,0,6,-2,0,10,1,0,5,1,-7,-5,-1,-5,-8,-7,9,0,-2,-5,6,-13,-1,-2,2,-9,-2,-6,-2,-12,-10};
inline constexpr int8_t D13_13_1[]={10,0,0,-1,-2,-6,-10,-6,12,4,3,-5,4,-9,-2,-11,0,0,-20,-1,0,0,-10,-1,0,0,-11,-3,0,0,-7,0,3,-2,0,-4,1,-1,-2,-5,9,2,3,-3,1,-2,-1,-8,0,0,-8,-11,0,0,-12,-2,0,0,-2,-9,0,0,-3,4};
inline constexpr int8_t D13_13_2[]={-3,5,-4,-1,6,13,-8,0,-11,2,-1,1,2,6,-10,-1,-6,-6,0,0,-5,10,-4,1,-6,-1,0,0,-14,-1,-1,0,-4,1,-11,-4,0,15,-4,10,-19,-1,-4,6,-2,13,-6,9,-9,-5,1,-1,-6,9,-11,1,-4,4,-1,4,-10,7,-7,10};
inline constexpr int8_t D13_13_3[]={13,-9,11,0,-9,0,-11,0,2,-10,1,-5,5,0,0,0,-2,-16,-7,-11,-12,0,-17,0,-8,-13,-9,-10,4,0,3,0,2,-2,1,-1,-2,0,-4,0,1,0,-1,-2,-10,0,-13,0,2,-6,1,-1,-1,0,-3,0,0,-9,-2,-2,-3,0,-7,0};
inline constexpr int8_t D13_13_4[]={-1,-3,5,1,-1,-5,7,1,1,1,-1,1,1,-5,3,-1,0,-4,-1,1,0,-17,5,-6,0,-1,4,2,0,-3,-3,6,-2,-2,8,-1,-8,2,3,0,-12,1,5,-2,-11,1,-1,-4,0,0,10,-5,-6,0,0,-7,0,0,10,-2,3,0,-2,-10};
inline constexpr int8_t D13_13_5[]={1,-8,-8,-6,-5,-2,1,-1,-5,10,-12,1,-1,4,-1,0,5,9,-2,9,1,7,0,0,0,7,-7,4,-3,1,-2,6,1,1,-8,-4,-3,-3,0,2,-2,3,-16,0,-4,-1,-1,3,1,3,1,7,-1,-8,0,1,1,3,-11,6,-3,5,-5,9};
template<class Model> inline unsigned spectral12C(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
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
  const int f0=int(int(q));
  const int f1=int(int(c));
  const int f3=int(int(q)-int(r)+512);
  const int f5=int(int(model.getAdaptRateWeight()));
  const int f7=int(int(fast.second>>6));
  const int f8=int(int(slow.first>>6));
  const int f9=int(int(slow.second>>6));
  const int f12=int(int(a.inter));
  const int f19=int(int(a.mask));
  const int f26=int(int(a.step));
  const int f29=int(int(a.state));
  const int f30=int(int(a.group));
  const int f33=int(int(a.x+a.y));
  const int f34=int(int(min(a.x,a.y)));
  const int f36=int(int(end));
  const int f40=int(int((64*end)>>extent));
  const int f43=int(int((a.y<<6)>>min(10,int(a.lh))));
  const int f44=int(int(e.prediction));
  const int f46=int(int(p.token(0)));
  const int f47=int(int(p.token(1)));
  const int f54=int(256+endX-X);
  const int f55=int(256+endY-Y);
  const int f57=int(std::abs(ex*py-ey*px));
  const int f63=int(last-s);
  const int f116=int(x0);
  const int f117=int(y0);
  const int f121=int(nbits(B));
  const int f129=int(std::abs(x0-u0)+std::abs(y0-v0));
  const int f133=int(512+std::abs(px-U)+std::abs(py-V));
  const int f134=int(nbits(D));
  const int f142=int(energy);
  const int f145=int(64+energy-2*occ);
  const int f176=int(int(a.nz)*int(a.step));
  const int zA=A13_12_0[(unsigned(f7>510)<<0) | (unsigned(f55>254)<<1) | (unsigned(f19>9)<<2) | (unsigned(f44>4)<<3) | (unsigned(f57>14)<<4) | (unsigned(f46>644)<<5)]+
    A13_12_1[(unsigned(f7>510)<<0) | (unsigned((int64_t(128*D)>=int64_t(64)*(radial+1)))<<1) | (unsigned(f116>96)<<2) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(43)*(int(end)+1)))<<3) | (unsigned(f1>209)<<4) | (unsigned((int64_t(64*int(a.nz))>=int64_t(21)*(1+std::max(0,16-int(a.step)))))<<5)]+
    A13_12_2[(unsigned(f7>510)<<0) | (unsigned((known && int64_t(64*(512-int(q)))>=int64_t(47)*(std::max(1,512+int(q)*(int(a.step)-1)))))<<1) | (unsigned(f57>25)<<2) | (unsigned(f8>155)<<3) | (unsigned((int64_t(128*radial)>=int64_t(32)*(B)))<<4) | (unsigned(f29>1)<<5)]+
    A13_12_3[(unsigned(f9>510)<<0) | (unsigned((int64_t(128*(1+x0+y0))>=int64_t(150)*(1+u0+v0)))<<1) | (unsigned((known && int64_t(64*(512-int(q)))>=int64_t(1)*(std::max(1,512+int(q)*(int(a.step)-1)))))<<2) | (unsigned(f19>11)<<3) | (unsigned(f26>9)<<4) | (unsigned(f12>0)<<5)]+
    A13_12_4[(unsigned(f9>510)<<0) | (unsigned(f8>362)<<1) | (unsigned(f40>14)<<2) | (unsigned(f116>8)<<3) | (unsigned(f121>9)<<4) | (unsigned(f117>128)<<5)]+
    A13_12_5[(unsigned(f9>510)<<0) | (unsigned(f5>18)<<1) | (unsigned(f129>112)<<2) | (unsigned(f1>228)<<3) | (unsigned(f63>9)<<4) | (unsigned(f46>692)<<5)];
  const int zB=B13_12_0[(unsigned(f7>510)<<0) | (unsigned(f55>254)<<1) | (unsigned(f19>9)<<2) | (unsigned(f44>4)<<3) | (unsigned((int64_t(128*occ)>=int64_t(43)*(mass+1)))<<4) | (unsigned(f54>254)<<5)]+
    B13_12_1[(unsigned(f7>510)<<0) | (unsigned(f57>18)<<1) | (unsigned(f116>96)<<2) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(41)*(int(end)+1)))<<3) | (unsigned((int64_t(128*D)>=int64_t(86)*(radial+1)))<<4) | (unsigned(f47>734)<<5)]+
    B13_12_2[(unsigned(f7>510)<<0) | (unsigned((known && int64_t(64*(512-int(q)))>=int64_t(47)*(std::max(1,512+int(q)*(int(a.step)-1)))))<<1) | (unsigned(f57>14)<<2) | (unsigned(f0>226)<<3) | (unsigned(f142>0)<<4) | (unsigned(f1>193)<<5)]+
    B13_12_3[(unsigned(f9>510)<<0) | (unsigned(f134>8)<<1) | (unsigned((int64_t(128*int(q))>=int64_t(88)*(int(q)+1+(512-int(q))*(k+1))))<<2) | (unsigned((n && int64_t(1024)>=int64_t(69)*(n+1)))<<3) | (unsigned(f43>20)<<4) | (unsigned(f40>14)<<5)]+
    B13_12_4[(unsigned(f9>510)<<0) | (unsigned(f19>11)<<1) | (unsigned(f33>4)<<2) | (unsigned(f8>505)<<3) | (unsigned(f12>0)<<4) | (unsigned((int64_t(int(a.ptr)*256)>=int64_t(27)*(std::max(1,int(end)))))<<5)]+
    B13_12_5[(unsigned(f9>510)<<0) | (unsigned(f30>1)<<1) | (unsigned(f46>692)<<2) | (unsigned(f54>258)<<3) | (unsigned((int64_t(128*(1+x0+y0))>=int64_t(150)*(1+u0+v0)))<<4) | (unsigned(f176>16)<<5)];
  const int zC=C13_12_0[(unsigned(f9>510)<<0) | (unsigned(f55>254)<<1) | (unsigned(f34>1)<<2) | (unsigned(f40>14)<<3) | (unsigned(f43>12)<<4) | (unsigned(f145>62)<<5)]+
    C13_12_1[(unsigned(f9>510)<<0) | (unsigned((int64_t(128*D)>=int64_t(64)*(radial+1)))<<1) | (unsigned(f46>756)<<2) | (unsigned(f63>9)<<3) | (unsigned(f8>378)<<4) | (unsigned(f43>20)<<5)]+
    C13_12_2[(unsigned(f9>510)<<0) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(4)*(T)))<<1) | (unsigned(f36>38)<<2) | (unsigned((int64_t(128*(1+x0+y0))>=int64_t(150)*(1+u0+v0)))<<3) | (unsigned(f145>62)<<4) | (unsigned(f29>1)<<5)]+
    C13_12_3[(unsigned(f9>510)<<0) | (unsigned(f116>96)<<1) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(45)*(int(end)+1)))<<2) | (unsigned(f47>777)<<3) | (unsigned(f133>516)<<4) | (unsigned((int64_t(128*int(q))>=int64_t(52)*(int(q)+1+(512-int(q))*(k+1))))<<5)]+
    C13_12_4[(unsigned((int64_t(128*(px+1))>=int64_t(10)*(1+U+V)))<<0) | (unsigned(f44>4)<<1) | (unsigned(f1>514)<<2) | (unsigned((int64_t(int(a.ptr)*256)>=int64_t(180)*(std::max(1,int(end)))))<<3) | (unsigned((int64_t(64*(ex*px+ey*py))>=int64_t(69)*(T)))<<4) | (unsigned((int64_t(128*(1+x0+y0))>=int64_t(60)*(1+u0+v0)))<<5)]+
    C13_12_5[(unsigned(f116>192)<<0) | (unsigned(f7>474)<<1) | (unsigned(f5>25)<<2) | (unsigned(f3>512)<<3) | (unsigned(f142>0)<<4) | (unsigned(f8>444)<<5)];
  const int sum=(zA+zB+2*zC)/4;
  const int delta=(23*sum+(sum<0?-32:32))/64;
  return delta?AtgE4::odds[(48+std::clamp(delta,-48,48))*512+m]:m;
}
template<class Model> inline unsigned spectral12D(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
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
  const int f0=int(int(q));
  const int f1=int(int(c));
  const int f5=int(int(model.getAdaptRateWeight()));
  const int f6=int(int(fast.first>>6));
  const int f7=int(int(fast.second>>6));
  const int f8=int(int(slow.first>>6));
  const int f9=int(int(slow.second>>6));
  const int f12=int(int(a.inter));
  const int f19=int(int(a.mask));
  const int f26=int(int(a.step));
  const int f29=int(int(a.state));
  const int f30=int(int(a.group));
  const int f33=int(int(a.x+a.y));
  const int f40=int(int((64*end)>>extent));
  const int f42=int(int((a.x<<6)>>min(10,int(a.lw))));
  const int f43=int(int((a.y<<6)>>min(10,int(a.lh))));
  const int f44=int(int(e.prediction));
  const int f46=int(int(p.token(0)));
  const int f47=int(int(p.token(1)));
  const int f51=int(bits(R));
  const int f54=int(256+endX-X);
  const int f55=int(256+endY-Y);
  const int f57=int(std::abs(ex*py-ey*px));
  const int f63=int(last-s);
  const int f71=int(64+bits(last)-bits(s));
  const int f116=int(x0);
  const int f117=int(y0);
  const int f121=int(nbits(B));
  const int f129=int(std::abs(x0-u0)+std::abs(y0-v0));
  const int f134=int(nbits(D));
  const int f142=int(energy);
  const int f145=int(64+energy-2*occ);
  const int f176=int(int(a.nz)*int(a.step));
  const int zA=A13_12_0[(unsigned(f7>510)<<0) | (unsigned(f55>254)<<1) | (unsigned(f19>9)<<2) | (unsigned(f44>4)<<3) | (unsigned(f57>14)<<4) | (unsigned(f46>644)<<5)]+
    A13_12_1[(unsigned(f7>510)<<0) | (unsigned((int64_t(128*D)>=int64_t(64)*(radial+1)))<<1) | (unsigned(f116>96)<<2) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(43)*(int(end)+1)))<<3) | (unsigned(f1>209)<<4) | (unsigned((int64_t(64*int(a.nz))>=int64_t(21)*(1+std::max(0,16-int(a.step)))))<<5)]+
    A13_12_2[(unsigned(f7>510)<<0) | (unsigned((known && int64_t(64*(512-int(q)))>=int64_t(47)*(std::max(1,512+int(q)*(int(a.step)-1)))))<<1) | (unsigned(f57>25)<<2) | (unsigned(f8>155)<<3) | (unsigned((int64_t(128*radial)>=int64_t(32)*(B)))<<4) | (unsigned(f29>1)<<5)]+
    A13_12_3[(unsigned(f9>510)<<0) | (unsigned((int64_t(128*(1+x0+y0))>=int64_t(150)*(1+u0+v0)))<<1) | (unsigned((known && int64_t(64*(512-int(q)))>=int64_t(1)*(std::max(1,512+int(q)*(int(a.step)-1)))))<<2) | (unsigned(f19>11)<<3) | (unsigned(f26>9)<<4) | (unsigned(f12>0)<<5)]+
    A13_12_4[(unsigned(f9>510)<<0) | (unsigned(f8>362)<<1) | (unsigned(f40>14)<<2) | (unsigned(f116>8)<<3) | (unsigned(f121>9)<<4) | (unsigned(f117>128)<<5)]+
    A13_12_5[(unsigned(f9>510)<<0) | (unsigned(f5>18)<<1) | (unsigned(f129>112)<<2) | (unsigned(f1>228)<<3) | (unsigned(f63>9)<<4) | (unsigned(f46>692)<<5)];
  const int zB=B13_12_0[(unsigned(f7>510)<<0) | (unsigned(f55>254)<<1) | (unsigned(f19>9)<<2) | (unsigned(f44>4)<<3) | (unsigned((int64_t(128*occ)>=int64_t(43)*(mass+1)))<<4) | (unsigned(f54>254)<<5)]+
    B13_12_1[(unsigned(f7>510)<<0) | (unsigned(f57>18)<<1) | (unsigned(f116>96)<<2) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(41)*(int(end)+1)))<<3) | (unsigned((int64_t(128*D)>=int64_t(86)*(radial+1)))<<4) | (unsigned(f47>734)<<5)]+
    B13_12_2[(unsigned(f7>510)<<0) | (unsigned((known && int64_t(64*(512-int(q)))>=int64_t(47)*(std::max(1,512+int(q)*(int(a.step)-1)))))<<1) | (unsigned(f57>14)<<2) | (unsigned(f0>226)<<3) | (unsigned(f142>0)<<4) | (unsigned(f1>193)<<5)]+
    B13_12_3[(unsigned(f9>510)<<0) | (unsigned(f134>8)<<1) | (unsigned((int64_t(128*int(q))>=int64_t(88)*(int(q)+1+(512-int(q))*(k+1))))<<2) | (unsigned((n && int64_t(1024)>=int64_t(69)*(n+1)))<<3) | (unsigned(f43>20)<<4) | (unsigned(f40>14)<<5)]+
    B13_12_4[(unsigned(f9>510)<<0) | (unsigned(f19>11)<<1) | (unsigned(f33>4)<<2) | (unsigned(f8>505)<<3) | (unsigned(f12>0)<<4) | (unsigned((int64_t(int(a.ptr)*256)>=int64_t(27)*(std::max(1,int(end)))))<<5)]+
    B13_12_5[(unsigned(f9>510)<<0) | (unsigned(f30>1)<<1) | (unsigned(f46>692)<<2) | (unsigned(f54>258)<<3) | (unsigned((int64_t(128*(1+x0+y0))>=int64_t(150)*(1+u0+v0)))<<4) | (unsigned(f176>16)<<5)];
  const int zD=D13_12_0[(unsigned(f7>510)<<0) | (unsigned(f19>9)<<1) | (unsigned(f57>8)<<2) | (unsigned((n && int64_t(1024)>=int64_t(69)*(n+1)))<<3) | (unsigned(f1>186)<<4) | (unsigned(f51>5)<<5)]+
    D13_12_1[(unsigned(f7>510)<<0) | (unsigned((int64_t(64*X)>=int64_t(17)*(std::max(1,endX))))<<1) | (unsigned(f26>9)<<2) | (unsigned(f145>62)<<3) | (unsigned((int64_t(128*D)>=int64_t(64)*(B)))<<4) | (unsigned(f134>7)<<5)]+
    D13_12_2[(unsigned(f7>510)<<0) | (unsigned(f44>4)<<1) | (unsigned(f46>908)<<2) | (unsigned(f129>112)<<3) | (unsigned((int64_t(64*int(a.nz))>=int64_t(25)*(18-min(16,int(a.step)))))<<4) | (unsigned(f142>0)<<5)]+
    D13_12_3[(unsigned(f7>510)<<0) | (unsigned(f0>506)<<1) | (unsigned(f19>9)<<2) | (unsigned(f71>66)<<3) | (unsigned((int64_t(128*(px+py+1))>=int64_t(77)*(U+V+1)))<<4) | (unsigned(f6>306)<<5)]+
    D13_12_4[(unsigned(f7>510)<<0) | (unsigned(f42>16)<<1) | (unsigned(f33>12)<<2) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(41)*(int(end)+1)))<<3) | (unsigned((int64_t(64*int(a.nz))>=int64_t(17)*(18-min(16,int(a.step)))))<<4) | (unsigned((int64_t(64*endX)>=int64_t(28)*(std::max(1,endX+endY))))<<5)]+
    D13_12_5[(unsigned(f7>510)<<0) | (unsigned(f0>509)<<1) | (unsigned((int64_t(128*D)>=int64_t(96)*(radial+1)))<<2) | (unsigned(f1>209)<<3) | (unsigned(f46>688)<<4) | (unsigned((int64_t(64*int(a.nz))>=int64_t(8)*(18-min(16,int(a.step)))))<<5)];
  const int sum=(zA+zB+2*zD)/4;
  const int delta=(23*sum+(sum<0?-32:32))/64;
  return delta?AtgE4::odds[(48+std::clamp(delta,-48,48))*512+m]:m;
}
template<class Model> inline unsigned spectral13C(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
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
  const int f0=int(int(q));
  const int f1=int(int(c));
  const int f2=int(int(r));
  const int f3=int(int(q)-int(r)+512);
  const int f6=int(int(fast.first>>6));
  const int f7=int(int(fast.second>>6));
  const int f8=int(int(slow.first>>6));
  const int f9=int(int(slow.second>>6));
  const int f12=int(int(a.inter));
  const int f14=int(int(a.lw));
  const int f15=int(int(a.lh));
  const int f19=int(int(a.mask));
  const int f20=int(int(a.lw+a.lh));
  const int f23=int(int(a.sub));
  const int f24=int(int(a.x));
  const int f25=int(int(a.y));
  const int f31=int(int(a.ptr));
  const int f34=int(int(min(a.x,a.y)));
  const int f42=int(int((a.x<<6)>>min(10,int(a.lw))));
  const int f44=int(int(e.prediction));
  const int f46=int(int(p.token(0)));
  const int f47=int(int(p.token(1)));
  const int f54=int(256+endX-X);
  const int f57=int(std::abs(ex*py-ey*px));
  const int f63=int(last-s);
  const int f79=int(int(a.qp)+2*bits(T));
  const int f116=int(x0);
  const int f117=int(y0);
  const int f118=int(u0);
  const int f119=int(v0);
  const int f120=int(nbits(A));
  const int f131=int(std::max(x0,y0));
  const int f134=int(nbits(D));
  const int f135=int(nbits(radial));
  const int f140=int(mass);
  const int f142=int(energy);
  const int f143=int(64+energy-occ);
  const int f148=int(64+energy-2*k);
  const int f149=int(64+energy-4*k);
  const int f177=int(k*nbits(A));
  const int zA=A13_13_0[(unsigned(f6>166)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(70)*(std::max(1,int(end)))))<<1) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(6)*(T)))<<2) | (unsigned(f116>96)<<3) | (unsigned(f46>827)<<4) | (unsigned(f44>5)<<5)]+
    A13_13_1[(unsigned(f8>374)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(129)*(std::max(1,int(end)))))<<1) | (unsigned(f54>254)<<2) | (unsigned(f42>12)<<3) | (unsigned(f116>16)<<4) | (unsigned((int64_t(64*int(a.nz))>=int64_t(41)*(1+std::max(0,16-int(a.step)))))<<5)]+
    A13_13_2[(unsigned(f6>260)<<0) | (unsigned((int64_t(64*R)>=int64_t(22)*(T)))<<1) | (unsigned(f7>92)<<2) | (unsigned(f19>13)<<3) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(17)*(T)))<<4) | (unsigned(f20>7)<<5)]+
    A13_13_3[(unsigned(f9>38)<<0) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(60)*(int(end)+1)))<<1) | (unsigned(f131>128)<<2) | (unsigned((int64_t(64*(ex*px+ey*py))>=int64_t(43)*(T)))<<3) | (unsigned(f57>3)<<4) | (unsigned(f24>5)<<5)]+
    A13_13_4[(unsigned(f3>544)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(205)*(std::max(1,int(end)))))<<1) | (unsigned((int64_t(64*int(a.nz))>=int64_t(54)*(1+std::max(0,16-int(a.step)))))<<2) | (unsigned(f117>8)<<3) | (unsigned((int64_t(64*X)>=int64_t(29)*(std::max(1,X+Y))))<<4) | (unsigned(f20>11)<<5)]+
    A13_13_5[(unsigned(f2>410)<<0) | (unsigned(f44>5)<<1) | (unsigned(f12>0)<<2) | (unsigned(f1>651)<<3) | (unsigned(f177>22)<<4) | (unsigned(f42>2)<<5)];
  const int zB=B13_13_0[(unsigned((int64_t(128*occ)>=int64_t(74)*(mass+1)))<<0) | (unsigned(f143>71)<<1) | (unsigned(f6>399)<<2) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(6)*(T)))<<3) | (unsigned(f6>154)<<4) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(70)*(std::max(1,int(end)))))<<5)]+
    B13_13_1[(unsigned(f116>96)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(129)*(std::max(1,int(end)))))<<1) | (unsigned(f23>2)<<2) | (unsigned(f118>160)<<3) | (unsigned(f143>62)<<4) | (unsigned(f34>1)<<5)]+
    B13_13_2[(unsigned(f44>5)<<0) | (unsigned(f6>260)<<1) | (unsigned(f12>0)<<2) | (unsigned(f1>651)<<3) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(17)*(T)))<<4) | (unsigned(f20>7)<<5)]+
    B13_13_3[(unsigned(f9>38)<<0) | (unsigned(f142>10)<<1) | (unsigned((int64_t(128*occ)>=int64_t(54)*(mass+1)))<<2) | (unsigned(f54>254)<<3) | (unsigned(f131>160)<<4) | (unsigned((int64_t(64*(ex*px+ey*py))>=int64_t(46)*(T)))<<5)]+
    B13_13_4[(unsigned(f0>98)<<0) | (unsigned(f19>13)<<1) | (unsigned((int64_t(64*R)>=int64_t(22)*(T)))<<2) | (unsigned(f31>8)<<3) | (unsigned(f120>14)<<4) | (unsigned(f116>16)<<5)]+
    B13_13_5[(unsigned(f3>544)<<0) | (unsigned((int64_t(64*int(a.nz))>=int64_t(54)*(1+std::max(0,16-int(a.step)))))<<1) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(205)*(std::max(1,int(end)))))<<2) | (unsigned(f42>12)<<3) | (unsigned(f31>22)<<4) | (unsigned(f25>1)<<5)];
  const int zC=C13_13_0[(unsigned((int64_t(128*occ)>=int64_t(74)*(mass+1)))<<0) | (unsigned(f142>11)<<1) | (unsigned(f142>5)<<2) | (unsigned(f135>15)<<3) | (unsigned(f57>3)<<4) | (unsigned(f63>14)<<5)]+
    C13_13_1[(unsigned(f6>154)<<0) | (unsigned(f148>72)<<1) | (unsigned(f0>412)<<2) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(123)*(std::max(1,int(end)))))<<3) | (unsigned(f116>96)<<4) | (unsigned(f31>19)<<5)]+
    C13_13_2[(unsigned((int64_t(128*(px+1)*(py+1))>=int64_t(129)*((U+1)*(V+1))))<<0) | (unsigned(f7>95)<<1) | (unsigned((int64_t(64*R)>=int64_t(30)*(T)))<<2) | (unsigned(f20>7)<<3) | (unsigned(f79>104)<<4) | (unsigned((int64_t(64*int(a.nz))>=int64_t(51)*(1+std::max(0,16-int(a.step)))))<<5)]+
    C13_13_3[(unsigned(f24>1)<<0) | (unsigned(f42>12)<<1) | (unsigned(f118>160)<<2) | (unsigned((int64_t(128*D)>=int64_t(1)*(B)))<<3) | (unsigned(f46>897)<<4) | (unsigned(f25>1)<<5)]+
    C13_13_4[(unsigned(f9>36)<<0) | (unsigned((int64_t(int(a.ptr)*256)>=int64_t(107)*(std::max(1,int(end)))))<<1) | (unsigned(f14>4)<<2) | (unsigned(f140>1)<<3) | (unsigned(f47>746)<<4) | (unsigned(f134>12)<<5)]+
    C13_13_5[(unsigned(f149>50)<<0) | (unsigned(f3>556)<<1) | (unsigned(f119>16)<<2) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(19)*(T)))<<3) | (unsigned(f8>351)<<4) | (unsigned(f15>4)<<5)];
  const int sum=(zA+zB+2*zC)/4;
  const int delta=(23*sum+(sum<0?-32:32))/64;
  return delta?AtgE4::odds[(48+std::clamp(delta,-48,48))*512+m]:m;
}
template<class Model> inline unsigned spectral13D(const AtgPath::State&p,unsigned c,unsigned r,unsigned m,unsigned previous,const Model&model)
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
  const int f0=int(int(q));
  const int f1=int(int(c));
  const int f2=int(int(r));
  const int f3=int(int(q)-int(r)+512);
  const int f6=int(int(fast.first>>6));
  const int f7=int(int(fast.second>>6));
  const int f8=int(int(slow.first>>6));
  const int f9=int(int(slow.second>>6));
  const int f11=int(int(std::clamp(int(((int(slow.first)-int(slow.second))>=0?(int(slow.first)-int(slow.second))/16:-1-((-1-(int(slow.first)-int(slow.second)))/16)))+1024,0,2048)));
  const int f12=int(int(a.inter));
  const int f15=int(int(a.lh));
  const int f16=int(int(a.depth));
  const int f19=int(int(a.mask));
  const int f20=int(int(a.lw+a.lh));
  const int f22=int(int(a.plane));
  const int f23=int(int(a.sub));
  const int f24=int(int(a.x));
  const int f25=int(int(a.y));
  const int f31=int(int(a.ptr));
  const int f33=int(int(a.x+a.y));
  const int f34=int(int(min(a.x,a.y)));
  const int f36=int(int(end));
  const int f37=int(int(bucket(end)));
  const int f42=int(int((a.x<<6)>>min(10,int(a.lw))));
  const int f44=int(int(e.prediction));
  const int f45=int(int(previous));
  const int f46=int(int(p.token(0)));
  const int f47=int(int(p.token(1)));
  const int f54=int(256+endX-X);
  const int f57=int(std::abs(ex*py-ey*px));
  const int f116=int(x0);
  const int f117=int(y0);
  const int f118=int(u0);
  const int f120=int(nbits(A));
  const int f131=int(std::max(x0,y0));
  const int f136=int(int(a.qp)+2*nbits(A));
  const int f142=int(energy);
  const int f143=int(64+energy-occ);
  const int f177=int(k*nbits(A));
  const int zA=A13_13_0[(unsigned(f6>166)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(70)*(std::max(1,int(end)))))<<1) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(6)*(T)))<<2) | (unsigned(f116>96)<<3) | (unsigned(f46>827)<<4) | (unsigned(f44>5)<<5)]+
    A13_13_1[(unsigned(f8>374)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(129)*(std::max(1,int(end)))))<<1) | (unsigned(f54>254)<<2) | (unsigned(f42>12)<<3) | (unsigned(f116>16)<<4) | (unsigned((int64_t(64*int(a.nz))>=int64_t(41)*(1+std::max(0,16-int(a.step)))))<<5)]+
    A13_13_2[(unsigned(f6>260)<<0) | (unsigned((int64_t(64*R)>=int64_t(22)*(T)))<<1) | (unsigned(f7>92)<<2) | (unsigned(f19>13)<<3) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(17)*(T)))<<4) | (unsigned(f20>7)<<5)]+
    A13_13_3[(unsigned(f9>38)<<0) | (unsigned((int64_t(64*int(a.ptr))>=int64_t(60)*(int(end)+1)))<<1) | (unsigned(f131>128)<<2) | (unsigned((int64_t(64*(ex*px+ey*py))>=int64_t(43)*(T)))<<3) | (unsigned(f57>3)<<4) | (unsigned(f24>5)<<5)]+
    A13_13_4[(unsigned(f3>544)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(205)*(std::max(1,int(end)))))<<1) | (unsigned((int64_t(64*int(a.nz))>=int64_t(54)*(1+std::max(0,16-int(a.step)))))<<2) | (unsigned(f117>8)<<3) | (unsigned((int64_t(64*X)>=int64_t(29)*(std::max(1,X+Y))))<<4) | (unsigned(f20>11)<<5)]+
    A13_13_5[(unsigned(f2>410)<<0) | (unsigned(f44>5)<<1) | (unsigned(f12>0)<<2) | (unsigned(f1>651)<<3) | (unsigned(f177>22)<<4) | (unsigned(f42>2)<<5)];
  const int zB=B13_13_0[(unsigned((int64_t(128*occ)>=int64_t(74)*(mass+1)))<<0) | (unsigned(f143>71)<<1) | (unsigned(f6>399)<<2) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(6)*(T)))<<3) | (unsigned(f6>154)<<4) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(70)*(std::max(1,int(end)))))<<5)]+
    B13_13_1[(unsigned(f116>96)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(129)*(std::max(1,int(end)))))<<1) | (unsigned(f23>2)<<2) | (unsigned(f118>160)<<3) | (unsigned(f143>62)<<4) | (unsigned(f34>1)<<5)]+
    B13_13_2[(unsigned(f44>5)<<0) | (unsigned(f6>260)<<1) | (unsigned(f12>0)<<2) | (unsigned(f1>651)<<3) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(17)*(T)))<<4) | (unsigned(f20>7)<<5)]+
    B13_13_3[(unsigned(f9>38)<<0) | (unsigned(f142>10)<<1) | (unsigned((int64_t(128*occ)>=int64_t(54)*(mass+1)))<<2) | (unsigned(f54>254)<<3) | (unsigned(f131>160)<<4) | (unsigned((int64_t(64*(ex*px+ey*py))>=int64_t(46)*(T)))<<5)]+
    B13_13_4[(unsigned(f0>98)<<0) | (unsigned(f19>13)<<1) | (unsigned((int64_t(64*R)>=int64_t(22)*(T)))<<2) | (unsigned(f31>8)<<3) | (unsigned(f120>14)<<4) | (unsigned(f116>16)<<5)]+
    B13_13_5[(unsigned(f3>544)<<0) | (unsigned((int64_t(64*int(a.nz))>=int64_t(54)*(1+std::max(0,16-int(a.step)))))<<1) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(205)*(std::max(1,int(end)))))<<2) | (unsigned(f42>12)<<3) | (unsigned(f31>22)<<4) | (unsigned(f25>1)<<5)];
  const int zD=D13_13_0[(unsigned((int64_t(128*occ)>=int64_t(74)*(mass+1)))<<0) | (unsigned(f44>4)<<1) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(78)*(std::max(1,int(end)))))<<2) | (unsigned(f6>79)<<3) | (unsigned(f36>6)<<4) | (unsigned(f47>1282)<<5)]+
    D13_13_1[(unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(15)*(T)))<<0) | (unsigned(f6>173)<<1) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(52)*(std::max(1,int(end)))))<<2) | (unsigned(f19>9)<<3) | (unsigned(f6>406)<<4) | (unsigned(f16>2)<<5)]+
    D13_13_2[(unsigned(f116>128)<<0) | (unsigned((int64_t(128*k*int(a.ptr))>=int64_t(129)*(std::max(1,int(end)))))<<1) | (unsigned(f54>254)<<2) | (unsigned(f143>63)<<3) | (unsigned(f33>8)<<4) | (unsigned(f9>39)<<5)]+
    D13_13_3[(unsigned(f37>8)<<0) | (unsigned(f11>1015)<<1) | (unsigned(f22>1)<<2) | (unsigned(f136>110)<<3) | (unsigned((int64_t(64*X)>=int64_t(31)*(std::max(1,X+Y))))<<4) | (unsigned(f16>2)<<5)]+
    D13_13_4[(unsigned(f44>4)<<0) | (unsigned((int64_t(64*X)>=int64_t(11)*(std::max(1,endX))))<<1) | (unsigned(f42>2)<<2) | (unsigned(f3>520)<<3) | (unsigned(f15>5)<<4) | (unsigned(f47>908)<<5)]+
    D13_13_5[(unsigned(f42>16)<<0) | (unsigned(f31>29)<<1) | (unsigned(f8>258)<<2) | (unsigned((int64_t(64*std::abs(ex*py-ey*px))>=int64_t(6)*(T)))<<3) | (unsigned(f45>252)<<4) | (unsigned(f1>334)<<5)];
  const int sum=(zA+zB+2*zD)/4;
  const int delta=(23*sum+(sum<0?-32:32))/64;
  return delta?AtgE4::odds[(48+std::clamp(delta,-48,48))*512+m]:m;
}
template<class Model>
inline unsigned spectrum(const AtgPath::State&p,unsigned c,unsigned g,unsigned r,unsigned m,unsigned previous,const Model&model)
{
  if (p.a.inter)
  {
    if (p.mode==34 || p.mode==35)return m;
    return g==12?spectral12D(p,c,r,m,previous,model):spectral13D(p,c,r,m,previous,model);
  }
  if(g==13)return spectral13C(p,c,r,m,previous,model);
  if(p.mode==35)return m;
  return spectral12C(p,c,r,m,previous,model);
}
} // namespace Cross13

static vector<Term> restrict13[5][2];
int main(int argc,char**argv){
 string root=argv[1];
 for(int k=0;k<5;k++)for(int g=0;g<2;g++){
   ifstream in(root+(k==0?string("/radial13B"):string("/halo13")+char('A'+k-1))+"/"+to_string(g+12)+".fit");
   verify(bool(in),"missing fit");
   Term a;int group,pos;
   while(in>>group>>pos>>a.depth){
      verify(g+12==group&&pos==int(restrict13[k][g].size())&&a.depth<=6,"shape");
      for(int j=0;j<a.depth;j++)in>>a.f[j]>>a.t[j];
      for(int j=0;j<(1<<a.depth);j++)in>>a.val[j];
      verify(!in.fail(),"partial");restrict13[k][g].push_back(a);
   }
 }

 auto list=split(root,"main,classB,history,dev32");
 vector<array<unsigned long long,4>> counts(list.size());
 #pragma omp parallel for schedule(dynamic)
 for(unsigned z=0;z<list.size();z++){
   const auto&v=list[z];
   for(int i=0;i<v.count;i++){
      Picture f(v.path,v.key,i);auto ms=take<uint16_t>(keyfile(root,v,i)+".m");
      unsigned j=0; Trace tr{};AtgPath::State p{};p.mode=33;
      for(auto ev:f.events){
        if(ev.ctx>=65534)continue;
        const auto&a=f.view.at(j);tr.begin(a);
        unsigned c=ev.ctx,g=Atg82::families[c],r=ev.st>>6,y=ev.x,m=ms.at(j);
        if(g==12||g==13){
          Pre st;static_cast<States&>(st)=f.sts[j];
          Record rec;rec.make(c,g,r,m,st,a,f.ev[j],tr);
          unsigned base=g==12&&a.inter?r:m;
          Aligned13 input;input.measure(rec.u,g,base);
          int value[4]{};
          for(int k=1;k<4;++k)for(auto &test:restrict13[k<3?k:k+int(a.inter)][g-12]){
              int index=0;
              for(int b=0;b<test.depth;b++)index|=int(input.u[test.f[b]]>test.t[b])<<b;
              value[k]+=test.val[index];
          }
          int net=(value[1]+value[2]+2*value[3])/4;
          int step=(23*net+(net<0?-32:32))/64;
          unsigned expected=step?row(base,step):base;
          p.a=a;p.evidence=f.ev[j];
          p.spectra[0]=rec.u[124];p.spectra[1]=rec.u[125];p.spectra[2]=rec.u[121];p.spectra[3]=rec.u[122];
          if(p.a.edge==2)verify(!p.spectra[2]&&!p.spectra[3],"last exterior");
          if(p.a.ptr<1||p.a.ptr>rec.u[65]||!p.spectra[0]||!p.spectra[1])throw runtime_error("bad scan support");
          unsigned actual=Cross13::spectrum(p,c,g,r,base,p.lastRow,st);
          if(actual!=expected){
            cerr<<v.key<<" at "<<i<<" "<<j<<" "<<c<<" g "<<g<<" "<<base<<" -> "<<expected<<" got "<<actual<<endl;
            throw runtime_error("mismatch");
          }
          counts[z][2*unsigned(a.inter)+g-12]++;
        }
        tr.update(c,g,r,y,a);p.history=AtgE4::advance(p.history,c,y);p.lastRow=r;++j;
      }
   }
 }
 ofstream out(root+"/products13/checked.csv");
 out<<"case,I_sig,I_level,B_sig,B_level\n";
 for(unsigned k=0;k<list.size();k++){
    out<<list[k].key;
    for(auto count:counts[k])out<<','<<count;
    out<<'\n';
 }
 cout<<"verified "<<counts.size()<<" cases"<<endl;
}
