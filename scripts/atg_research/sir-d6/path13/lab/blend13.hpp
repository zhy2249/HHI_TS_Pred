#pragma once
#include <cstdint>
#include <algorithm>
#include <stdexcept>
#include <cstring>
#include <array>
#include <fstream>
namespace blend13 {
using std::clamp;
inline int rnd(int64_t z,int bits){return int((z+(1LL<<(bits-1)))>>bits);}
inline int nearest(int64_t z,int d){return int((z+(z<0?-d/2:d/2))/d);}
inline int mid(int r){return 2*r+1;}
inline constexpr auto inv=[](){
 std::array<uint16_t,256>w{};
 for(int r=0;r<256;r++){int u=2*r+1;w[r]=uint16_t((1<<28)/(u*(1024-u)+22020));}
 return w;
}();
template<int Mode>struct Coeff{int16_t state[37][Mode==1?1:7];};
template<>struct Coeff<0>{};
template<int K,int Mode>struct Model:Coeff<Mode>{
 uint8_t map[1362];int8_t atom[K][8];

 static constexpr int size=1362+8*K+37*(Mode==0?0:Mode==1?2:14);
 void read(const std::string&file,uint64_t expect){
  std::ifstream f(file,std::ios::binary);f.read((char*)this,size);
  if(!f||f.peek()!=EOF)throw std::runtime_error("model size");
  uint64_t sig=0;for(int j=0;j<size;j++)sig=sig*65599+((const uint8_t*)this)[j];
  if(expect&&sig!=expect)throw std::runtime_error("model digest");
  for(auto a:map)if(a>=K)throw std::runtime_error("invalid model ID");
 }
};
struct Rate{
 int32_t score=0,mass=0,age=0;
 inline int get(int u,const int16_t*w)const{
  int k=rnd(int(w[6])*u,6);
  return nearest((int64_t(score)+rnd(int64_t(age)*k,8))*1024,mass+16384);
 }
 inline void add(int v,int q){
  score+=v-rnd(score,11);mass+=rnd(q*(1024-q),8)-rnd(mass,11);age+=256-rnd(age,11);
 }
};
struct Sample{int u,m,v,b,q,k,h,s,t,c;};
template<int N> struct Context{};
template<>struct Context<1>{uint16_t ref[1362]{};};
template<>struct Context<2>{
 uint16_t ref[1362]{};Rate hist[1362]{};int last=0,base=0,prob=0,tag=0;
};
template<int K,int Mode>struct Decoder{
 Model<K,Mode> model{};
 Context<Mode> buf{};
 static_assert(sizeof(model)==Model<K,Mode>::size);
 void reset(){
  if constexpr(Mode!=0)std::memset(&buf,0,sizeof buf);
 }
 // signed coefficients are in Q8, values in Q9, correction in Q14
 inline int query(const Sample&a){
  int u=mid(a.u),q=mid(a.q);
  const int8_t* w=model.atom[model.map[a.c]];
  if constexpr(Mode==0)if(!model.map[a.c])return a.q;
  int slope=inv[std::min(a.u,511-a.u)];
  auto unit=[&](int y){return clamp(rnd(y*slope,9),-1280,1280);};
  int x=mid(a.m)-u,y=mid(a.v)-mid(a.m),z=mid(a.b)-mid(a.v),j=q-mid(a.b);
  int scale=clamp(a.s*32,-1280,1280);
  int k=clamp(nearest(a.k*512,12),-1280,1280),h=clamp(nearest(a.h*512,6),-1280,1280);
  int sum=w[0]*512+w[1]*scale+w[2]*unit(x)+w[3]*unit(y)+w[4]*unit(z)+w[5]*unit(j)+w[6]*k+w[7]*h;
  int d;
  if constexpr(Mode==0)d=rnd(sum,3);
  if constexpr(Mode!=0){
   auto&r=buf.ref[a.c];
   if((r>>10)!=a.t||!r){r=a.t*1024+u;if constexpr(Mode==2)buf.hist[a.c]={};}
   int du=u-(r&1023);auto*p=model.state[a.t];
   d=rnd(sum*16+p[0]*unit(du),7);
   if constexpr(Mode==2){
    d+=buf.hist[a.c].get(du,p);
    buf.last=a.c;buf.prob=q;buf.tag=a.t;
    buf.base=p[2]*x+p[3]*y+p[4]*z+p[5]*j-p[6]*du;
   }
  }
  return clamp(a.q+rnd(int64_t(q)*(1024-q)*clamp(d,-12288,12288),25),0,511);
 }
 inline void commit(int y){
  if constexpr(Mode==2)buf.hist[buf.last].add(rnd(buf.base+model.state[buf.tag][1]*(y*1024-buf.prob),6),buf.prob);
 }
};
}
