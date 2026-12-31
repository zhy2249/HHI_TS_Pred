#pragma once
#include "run18.hpp"
#include "tune21.hpp"
namespace try21{
using namespace update21;
struct B21{
 int16_t plan[16],theta[48][16][16];
};
static_assert(sizeof(B21)==24608);
struct Source:Study{
 vector<int16_t>signedSum;
 Source(const Meta&m,const string&part):Study(m,part),signedSum(x.n){
  Split21 mask;mask.init();
  run16::Tape tape;tape.load(".",m,x,"path16/work/keys/"+pad(m.id));
  for(size_t j=0;j<x.n;j++)signedSum[j]=mask.read(tape,x[j],j);
 }
};
struct Arm:direct18::Wave{
 const B21*law=nullptr;
 const int16_t*signs=nullptr;
 size_t position=0;int r0=0;
 int query(const Event&e,const Side&s){
  r0=e.role==37?512:e.u;
  return direct18::Wave::query(e,s);
 }
 void write(int y){
  int g=word.group,j=token&511;
  const auto&m=net.event[2*j+y];int sel=(net.palette[j]>>(4*y))&15;
  alignas(32)int16_t b[16];_mm256_store_si256((__m256i*)b,feed);
  Query21 q;q.set(r0,word.r,adapt.pending,role==37?0:amount,stage,value9(y),signs[position],y);
  int e=q.value[law->plan[0]];
  for(int l=0;l<16;l++){
   int code=nibble(m,l);int base=int8_t(net.lut[sel][0][code]);int gate=net.lut[sel][1][code];
   auto&w=law->theta[g][l];
   int k=64*w[0]+(64+e)*w[1];
   int delta=(clamp(int(b[l]),-6000,6000)*k+1024)>>11;
   int prod=0;for(int i=5+y;i<=14;i+=2)prod+=w[i]*q.value[i];
   int u=clamp(8*base-delta+((prod+4)>>3),-16128,16128);
   state.h[l]=int16_t(u+((gate*(int(state.h[l])-u)+128)>>8));
  }
 }
 void commit(int y){
  if(!law)direct18::Wave::commit(y);
  else{
   if(!writing){
    hist.finish(row,y);if(!hist.ongoing)write(y);
    filter.write(row,record,y,hist.ongoing);adapt.observe(t,y);
   }
   edge.push<0>(t,record,y);
   if(writing)signedKernel.commit(y);
  }
  position++;
 }
};
inline vector<B21> load21(string tag){
 ifstream f("path21/work/"+tag+".ctrl",ios::binary|ios::ate);assert(f);size_t n=f.tellg();assert(n>0&&n%sizeof(B21)==0);
 vector<B21>w(n/sizeof(B21));f.seekg(0);f.read((char*)w.data(),n);assert(f);return w;
}
}
