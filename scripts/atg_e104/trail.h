#pragma once
#include "E101/Evidence.h"
namespace e101 {
constexpr unsigned Extra=96;
using Gap=std::array<uint16_t,Extra>;
struct Trail{
  uint32_t stamp[20]{}; // event clock
  uint16_t saved[20]{},code[20]{};
  uint64_t stack=0;
  uint32_t pulse=0;
  uint16_t chain=0,prior=0;
  void see(int c,int q,int y,int k){
      unsigned g=families[c];
      stamp[g]=uint32_t(k)+1;saved[g]=uint16_t(1+2*q+y);code[g]=uint16_t(1+c);
      chain=prior==g+1?uint16_t(std::min(255,int(chain)+1)):1;
      prior=g+1;
      stack=(stack<<6)|((g+1)*2+y);
      pulse=(pulse<<2)|((unsigned(q>=256)!=unsigned(y))<<1)|unsigned(y);
  }
  Gap read(const Point&a,unsigned k)const{
      Gap z{};unsigned g=families[a.c];
      for(unsigned i=0;i<20;i++){
         z[i]=stamp[i]?bits(k+1-stamp[i]):0;
         z[i+20]=saved[i];z[i+40]=code[i];
      }
      z[60]=z[g];z[61]=saved[g];z[62]=code[g];
      z[63]=clip(2048+int(code[g])-1-int(a.c));
      z[64]=clip(1024+int(saved[g])-2*int(a.r));
      z[65]=clip(1024+int(saved[g]>>1)-int(a.r));
      z[66]=clip(chain);z[67]=clip(prior);
      z[68]=uint16_t(stack&4095);z[69]=uint16_t((stack>>6)&4095);
      z[70]=uint16_t((stack>>18)&4095);
      z[71]=uint16_t((stack>>24)&63);z[72]=uint16_t((stack>>30)&63);
      z[73]=uint16_t((stack>>36)&63);z[74]=uint16_t((stack>>42)&63);
      z[75]=uint16_t(pulse&15);z[76]=uint16_t(pulse&63);
      z[77]=uint16_t(__builtin_popcount(pulse&0x55555555));
      z[78]=uint16_t(__builtin_popcount(pulse&0xaaaaaaaa));
      z[79]=uint16_t(__builtin_popcount(pulse&0x5555));
      z[80]=uint16_t(__builtin_popcount(pulse&0xaaaa));
      z[81]=clip(int(z[60])+32-int(z[0]));
      z[82]=clip(32+int(z[2])-int(z[0]));
      z[83]=clip(32+int(z[10])-int(z[0]));z[84]=clip(32+int(z[10])-int(z[9]));
      z[85]=clip(32+int(z[13])-int(z[12]));z[86]=clip(32+int(z[12])-int(z[0]));
      z[87]=clip(32+int(z[16])-int(z[10]));
      z[88]=clip((saved[g]&1)+2*(code[g]==a.c+1));
      z[89]=uint16_t((stack>>6)&63);z[90]=uint16_t((stack>>12)&63);z[91]=uint16_t((stack>>18)&63);
      z[92]=stamp[g]?clip(int(std::min(65535u,k+1-stamp[g]))):0;
      z[93]=clip((saved[g]?1:0)+(saved[g]&1)*2);
      z[94]=clip(2048+int(code[g])-int(code[12]));
      z[95]=clip(2048+int(code[g])-int(code[13]));
      return z;
  }
};
}


