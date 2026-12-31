#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <array>
#include <map>
#include <vector>
namespace listen5{
using Key = std::pair<const void*,int>;
struct Entry{
 uint32_t tu;
 int poc,x,y,w,h,pl,mode;
};
inline std::map<Key,Entry> binding;
inline FILE*obs(const char*name){
 auto f=std::fopen(name,"wb");if(!f)std::abort();return f;
}
inline uint32_t now=0;
inline FILE* mapFile(){static auto fp=obs("map5.raw");return fp;}
inline FILE* seenFile(){static auto fp=obs("site5.raw");return fp;}
inline FILE* transFile(){static auto fp=obs("predict5.raw");return fp;}
template<class T,class I>void begin(const T&t,I id,uint32_t ordinal){
 auto&b=t.blocks[id];now=ordinal;
 binding[Key{&t,int(id)}]={ordinal,int(t.cs->slice->m_poc),int(b.x),int(b.y),int(b.width),int(b.height),int(id),int(t.cu->predMode)};
}
template<class T,class I>void bindsign(const T&t,I id){
 auto i=binding.find(Key{&t,int(id)});if(i==binding.end())std::abort();
 auto&b=t.blocks[id];auto z=i->second;
 if(z.poc!=t.cs->slice->m_poc||z.x!=b.x||z.y!=b.y)std::abort();
 now=z.tu;
}
inline void keep(uint32_t actual){
 unsigned z[]={actual,now};if(std::fwrite(z,sizeof(z),1,mapFile())!=1)std::abort();
}
inline void step(int x,int y){
 uint32_t r[]={now,unsigned(x|(y<<8))};
 if(std::fwrite(r,sizeof r,1,seenFile())!=1)std::abort();
}
struct Transform{
 float val[8][128][128]{};
 Transform(){
  for(int k=0;k<8;k++){
   int n=1<<k;
   for(int i=0;i<n;i++)for(int j=0;j<n;j++)
    val[k][i][j]=float(i?std::sqrt(2./n)*std::cos(3.141592653589793*(j+.5)*i/n):std::sqrt(1./n));
  }
 }
};
template<class T,class I>inline void spectrum(const T&t,I id,int qp,int basis){
 auto i=binding.find(Key{&t,int(id)});if(i==binding.end())return;
 auto z=i->second;auto&b=t.blocks[id];int w=b.width,h=b.height;
 if(z.poc!=t.cs->slice->m_poc||z.x!=b.x||z.y!=b.y||z.w!=w||z.h!=h)return;
 binding.erase(i);
 if(!w||!h||w>128||h>128||(w&(w-1))||(h&(h-1)))std::abort();
 static const Transform tr;
 const auto q=t.cs->getPredBuf(b);
 int ix=__builtin_ctz(unsigned(w)),iy=__builtin_ctz(unsigned(h));
 float buf[128*128],dct[128*128],e=0;
 int16_t c[128*128];
 int mean=0;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)mean+=int(q.at(x,y));
 mean=(mean+(w*h)/2)/(w*h);
 for(int y=0;y<h;y++){
  float row[128];
  for(int x=0;x<w;x++){row[x]=float(int(q.at(x,y))-mean);e+=row[x]*row[x];}
  for(int u=0;u<w;u++){
   float s=0;
   for(int x=0;x<w;x++)s+=row[x]*tr.val[ix][u][x];
   buf[u*h+y]=s;
  }
 }
 double pow0=0;
 for(int u=0;u<w;u++)for(int v=0;v<h;v++){
  float s=0;
  for(int y=0;y<h;y++)s+=buf[u*h+y]*tr.val[iy][v][y];
  dct[v*w+u]=s;pow0+=double(s)*s;
 }
 if(std::abs(pow0-e)>std::max(.1,e*.002))std::abort();
 for(int j=0;j<w*h;j++)c[j]=int16_t(std::clamp(int(std::round(dct[j]*4)),-32767,32767));
 int head[]={int(z.tu),z.poc,z.x,z.y,w,h,int(id),qp,z.mode,mean,basis,int(t.jointCbCr)};
 auto*f=transFile();
 if(std::fwrite(head,sizeof(head),1,f)!=1||std::fwrite(c,2,w*h,f)!=size_t(w*h))std::abort();
}
}
