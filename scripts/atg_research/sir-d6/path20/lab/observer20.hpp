#pragma once
#include "measure18.hpp"
#include "run18.hpp"
namespace probe20{
constexpr int DIM=56, TASKS=37, TARGET=56;
struct Input20 {
 int16_t z[DIM];
 inline void fill(const Event&e,__m256i feat,const int16_t*h,__m256i block){
  z[0]=512;z[1]=16*fix3::scaleof(e.u);z[2]=16*(int(e.extra.quality&31)-14);
  z[3]=(int(e.lw)+e.lh-6)*96;z[4]=128*int(e.depth);z[5]=256*int(e.skip);
  z[6]=256*int(e.merge);z[7]=e.extra.recency*8;
  _mm256_storeu_si256((__m256i*)(z+8),feat);
  _mm256_storeu_si256((__m256i*)(z+24),_mm256_loadu_si256((const __m256i*)h));
  _mm256_storeu_si256((__m256i*)(z+40),block);
 }
};
inline void keep(string name,const string&txt){p5::save5("path20/tables/"+name+".csv",txt.data(),txt.size());}
struct Linear20{
 int16_t b[TASKS][DIM]{};
 int operator()(const Input20&x,int role)const{
  assert(role>=0&&role<TASKS);
  int64_t a=0;for(int j=0;j<DIM;j++)a+=int64_t(x.z[j])*b[role][j];
  return int(clamp<int64_t>((a+16384)>>15,-192,192));
 }
};
}
