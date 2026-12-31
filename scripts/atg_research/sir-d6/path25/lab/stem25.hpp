#pragma once
#include "schedule25.hpp"
namespace stem25{
using namespace span25;
constexpr int Len=64;
struct alignas(64) Coordinates{
 int8_t z[Len]{};
 static int cap(int x){return max(-112,min(112,x));}
 static int L(int r){return fix3::scaleof(r);}
 template<class Model>void fix(const Model&u,int p,int q,const Side&s,bool inferred){
  auto a=s.val;
  int root=L(p),final=L(q);
  z[0]=32;z[1]=cap(2*root);z[2]=(p>>2)-64;z[3]=cap(u.amount);z[4]=cap(u.secondary);
  z[5]=cap(u.stage*4);z[6]=cap(u.filter.shift*8);z[7]=cap((u.record-u.row)*8);
  z[8]=cap((q-p)/2);z[9]=cap(8*(final-root));z[10]=cap(int(u.pathScore+512)>>10);
  z[11]=inferred*32;z[12]=cap(8*int(u.reg)-28);
  z[13]=(q>>2)-64;z[14]=cap(u.amount+4*u.stage);z[15]=cap((q-u.record)*8);
  z[16]=cap(8*int(len(a[14]-a[15])));z[17]=cap(int(a[14])*4);z[18]=a[15]*12;z[19]=cap(int(a[8])*6);z[20]=cap(int(a[9])*8);
  z[21]=cap(8*int(len(a[10])));z[22]=cap(8*int(len(a[2]+a[3])));z[23]=cap(8*int(len(a[11])));
  z[24]=(a[7]&1)*32;z[25]=(a[7]>>1)*32;z[26]=s.layer*8;
  z[27]=cap(4*(int(u.word.key[0]&31)-12));z[28]=cap(32*int(u.word.key[0]>>5));z[29]=cap(4*int(a[6]));
  z[30]=cap(z[2]*z[3]>>5);z[31]=cap(z[2]*z[5]>>5);
  auto h=_mm256_srai_epi16(_mm256_add_epi16(u.xx,_mm256_set1_epi16(8)),4);
  _mm_storeu_si128((__m128i*)(z+32),_mm_packs_epi16(_mm256_castsi256_si128(h),_mm256_extracti128_si256(h,1)));
  int32_t r[8];memcpy(r,&u.ss,32);
  for(int i=0;i<8;i++)z[i+48]=cap((r[i]+512)>>10);
 }
 void local(int u,int id){
  z[56]=cap(2*L(u));z[57]=(u>>2)-64;
  z[58]=cap(abs(z[57]));z[59]=cap(z[56]-z[1]);
  z[60]=cap(z[2]*z[57]>>5);z[61]=cap(z[57]*z[3]>>5);
  z[62]=cap(z[57]*z[5]>>5);z[63]=id<445?0:id<711?32:64;
 }
};
}
