// g++ -O2 -std=c++17 example31.cpp -o example31
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
#include "plain31.hpp"
using namespace std;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool ok,const char*msg){if(!ok)throw runtime_error(msg);}
#include "read.inc"
struct One{int ctx,u,y;plain31::Local obs;};
template<int N>void test(){
 using State=plain31::Carry<N>;
 State writer,reader;writer.reset();reader.reset();
 Out out;
 // Deterministic synthetic symbols and common conditions. Only the arithmetic
 // writer sees y until the reader has actually recovered the next binary value.
 vector<One> track;uint32_t key=33;
 auto rnd=[&](){key=key*1664525u+1013904223u;return key>>16;};
 for(int t=0;t<16384;t++){
  int u=(t<1024)?t&511:std::clamp(302-int(rnd()%113),1,510);
  int ctx=rnd()%1362;
  int y=int(rnd()%512)<u;
  plain31::Local obs;
  if(plain31::coeff(ctx)){
   int nz=rnd()%6;
   obs=plain31::Local::bin(rnd()%16,rnd()%16,nz+rnd()%20,nz,1+(rnd()%16),rnd()%4);
  }else obs=plain31::Local::structure(rnd()%8,rnd()%8,rnd()%64);
  track.push_back({ctx,u,y,obs});
 }
 vector<int>row;
 for(auto&z:track){
  typename State::Pending v;
  int q=writer.read(v,z.ctx,z.u,z.obs);assert(q>=0&&q<=511);
  if(row.empty())assert(q==z.u);
  out.regular(z.y,q,nullptr);writer.update(v,z.y);row.push_back(q);
 }
 out.finish();
 pricecheck::Read input(out.buf);size_t t=0;
 for(auto&z:track){
  typename State::Pending v;
  auto q=reader.read(v,z.ctx,z.u,z.obs);
  unsigned y=input.regular(q);
  assert(row[t]==int(q)&&int(y)==z.y);reader.update(v,y);t++;
 }
 input.end();
 assert(!memcmp(&writer,&reader,sizeof writer));reader.reset();
 for(auto v:reader.w)assert(!v);
 cout<<"terms="<<N<<" bytes="<<sizeof reader<<" symbols="<<t<<" roundtrip=ok\n";
}
int main(){
 for(int u=0;u<512;u++)for(int f=0;f<3;f++){
  int prev=-1;
  for(int d=-32768;d<32768;d++){
   int q=single31::adjust(u,d,f);assert(q>=prev&&q>=0&&q<512);
   if(!d)assert(q==u);
   prev=q;
  }
 }
 test<1>();test<2>();test<4>();
}
