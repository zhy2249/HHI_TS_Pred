#pragma once
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <vector>
// No target truth value or unreconstructed sample in View.
namespace e8 {
struct Raw { uint16_t ctx,st,v; uint8_t lps,x; };
static_assert(sizeof(Raw)==8);
struct View {
  uint16_t site,node,tu,phase,inter,qp,channel,lw,lh,depth,qt,bt,split,part,legal,col;
  uint16_t lw0,lh0,aw0,ah0,left,above,sm,mode,skip,merge,affine,td,mask,ypos,bpos,rpos;
  uint16_t plane,sub,x,y,step,nz,kind,state,ns,group,ptr,edge;
};
static_assert(sizeof(View)==88);
inline View a{};
inline unsigned node=0,tu=0;
inline unsigned bucket(unsigned n) { return n ? 32-__builtin_clz(n) : 0; }
inline unsigned entryWidth=0;
inline unsigned nom=0;
inline void resetTU(){
  a.tu=++tu; a.phase=6;
  a.mask=a.ypos=a.bpos=a.rpos=a.plane=a.sub=a.x=a.y=a.step=a.nz=a.kind=a.state=a.ns=a.group=a.ptr=a.edge=0;
}
inline void resetCoeff(){
  a.sub=a.x=a.y=a.step=a.nz=a.kind=a.state=a.ns=a.group=a.ptr=a.edge=0;
}
}
#ifdef E8_MODEL
#include "model.hpp"
#endif
namespace e8 {
inline const char *dir=std::getenv("E8_DIR");
inline std::vector<Raw> raw;
inline std::vector<View> meta;
struct Witness {uint32_t reg,unit,split,nores,inherited,mask;};
inline std::vector<Witness> proof;
inline void nst(bool sbt,bool noResidual,bool enabled) {
 proof.push_back({unsigned(meta.size()),tu,unsigned(sbt),unsigned(noResidual),unsigned(enabled),a.mask});
}
inline int file=0;
inline void dump(const char* ext,const void* data,size_t bytes){
 if(!dir)return;
 const auto path=std::string(dir)+"/"+std::to_string(file)+ext;
 auto f=fopen(path.c_str(),"wb");
 if(!f||fwrite(data,1,bytes,f)!=bytes||fclose(f)!=0)throw std::runtime_error("cannot write capture");
}
inline void begin(const std::vector<uint8_t>& b){
 raw.clear(); meta.clear();proof.clear(); a={};node=tu=0;
 dump(".rbsp",b.data(),b.size());
#ifdef E8_MODEL
 live_reset();
#endif
}
inline unsigned prior(unsigned c,unsigned st,unsigned v){
 entryWidth=v; nom=st>>6; meta.push_back(a);
#ifdef E8_MODEL
 return live_prior(c,nom,a);
#else
 (void)c;
 return nom;
#endif
}
inline void done(unsigned c,unsigned st,unsigned bit,unsigned lps){
 raw.push_back({uint16_t(c),uint16_t(st),uint16_t(entryWidth),uint8_t(lps),uint8_t(bit)});
#ifdef E8_MODEL
 live_done(c,nom,a,bit);
#endif
}
inline void ep(unsigned x,unsigned n){
 while(n--){
  unsigned b=(x>>n)&1;
  raw.push_back({65534,0,0,0,uint8_t(b)});
#ifdef E8_MODEL
  live_ep(b);
#endif
 }
}
inline void term(unsigned v,bool x){raw.push_back({65535,0,uint16_t(v),2,uint8_t(x)});}
inline void end(){
 if(raw.empty()||raw.back().ctx!=65535||!raw.back().x)throw std::runtime_error("not a single terminated substream");
 dump(".ev",raw.data(),sizeof(Raw)*raw.size());
 if(!proof.empty())dump(".gates",proof.data(),sizeof(Witness)*proof.size());
 dump(".view",meta.data(),sizeof(View)*meta.size());++file;
}
}
