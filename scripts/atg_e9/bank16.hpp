#pragma once
// Score registers age on actual visits to their own cell. The row saved at the event is always the unshifted parent.
#include <cstdint>
#include <array>
#include <algorithm>
namespace Score16 {
constexpr int D=24;
using vec=std::array<int,D>;
template<int P> inline int centred(int v){
 return v<0?-(((-v)+(1<<(P-1)))>>P):((v+(1<<(P-1)))>>P);
}
struct Three{
 int f=0,m=0,s=0;
 void put(int e){
   f+=e-centred<3>(f);m+=e-centred<6>(m);s+=e-centred<9>(s);
 }
};
struct Model {
 Three local[20]{},all{},band[20][3]{},align[20]{},pol[20]{},self[1362]{},coarse[20][4]{},region[4]{};
 static int broad(unsigned g){return g<=1?0:g<=8?1:g<=13?2:3;}
 void vector(vec&v,unsigned g,unsigned c,int r,int q)const{
   int a=(q>r)-(q<r),b=q>=256?1:-1;
   auto take=[&](int k,const Three &s,int m=1){
     v[k]=s.f*m;v[k+1]=s.m*m;v[k+2]=s.s*m;
   };
   take(0,local[g]);take(3,all);take(6,band[g][a+1]);take(9,align[g],a);
   take(12,pol[g],b);take(15,self[c]);take(18,coarse[g][q>>7]);take(21,region[broad(g)]);
 }
 void update(int g,int c,int r,int q,int y){
    int e=1024*y-(2*q+1),a=(q>r)-(q<r),b=q>=256?1:-1;
    local[g].put(e);all.put(e);band[g][a+1].put(e);align[g].put(a*e);
    pol[g].put(b*e);self[c].put(e);coarse[g][q>>7].put(e);region[broad(g)].put(e);
 }
};
inline int displacement(int64_t v){
 int v0=int(v<0?-((-v+262144)>>19):((v+262144)>>19));
 return std::clamp(v0,-24,24);
}
} // namespace Score16
