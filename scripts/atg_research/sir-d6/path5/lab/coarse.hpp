#pragma once
#include "site5.hpp"
namespace node5{
constexpr int inputs=16,nbin=16;
struct Hint{
 uint8_t ix[inputs]{};
 int row(int i)const{return i*nbin+ix[i];}
 void build(const Position&z){
  const auto&t=z.t;const auto&p=z.adj;
  int w=logv(z.w)-1,h=logv(z.h)-1;
  int layer=z.layer,s=logv(t[8]),f=logv(t[6]);int m=0;
  auto use=[&](int a){ix[m++]=uint8_t(clip(a,15));};
  use(8*z.inter+clip(w+h-4,7));
  use(4*clip(w-2,3)+clip(h-2,3));
  use(2*layer+(z.channel!=0));
  use((int(z.qp)-80)/2);
  use(4*clip(logv(p[8]),3)+clip(logv(p[9]),3));
  use(4*clip(p[10]/3,3)+clip(p[11]/3,3));
  use(4*clip(p[12]/3,3)+clip(p[13]/3,3));
  use(4*clip(p[22]/2,3)+clip(p[23]/2,3));
  use(t[12]?s:0);
  use(t[12]?8+s-f:0);
  use(t[12]?t[11]/4:0);
  use(t[27]?1+clip((int(t[141])-90)/5,14):0);
  use(t[27]?7+int(t[137])-32:0);
  use(t[74]?t[89]+1:0);
  use(t[88]?4*clip(t[94],3)+clip(t[95],3):0);
  use(4*clip(t[62],3)+clip(t[63],3));
 }
};
inline void hintList(const Meta&m,std::vector<Hint>&v,std::vector<uint32_t>&at){
 std::ostringstream p;p<<"path5/work/nodes/"<<std::setw(3)<<std::setfill('0')<<m.id<<"/node.data";
 std::ifstream f(p.str(),std::ios::binary);assert(f);
 Position a{};uint32_t n=m.n+m.ep;at.resize(n);
 uint32_t i=0,j=0;while(f.read((char*)&a,sizeof a)){
  assert(a.at<n);while(i<a.at)at[i++]=j;
  if(a.w){j=v.size();Hint t;t.build(a);v.push_back(t);}else j=0;
 }
 while(i<n)at[i++]=j;
}
}
