#pragma once
#include "engine8.hpp"
namespace path8{
struct Descriptor{
 U key,layout;int8_t weight;U reserved;uint16_t base;
};
static_assert(sizeof(Descriptor)==6);
struct One{
 Descriptor map[Roles]{};Cell state[2048]{};
 int code=0,sum=0,slot=-1,weight=0,level=0,mode=0,scale=256,bound=0;
 int reads=0,clipped=0,peak=0,moves=0;
 void setup(int ix,int feedback,int amplify){
  mode=feedback;scale=amplify;level=ix/5;bound=128<<(ix%5);
  ifstream f("path8/work/plan8.map",ios::binary);f.seekg(ix*sizeof map);
  f.read((char*)map,sizeof map);assert(f);reset();
 }
 void reset(){fill_n(state,bound,Cell{});slot=-1;sum=code=0;}
 int read(const Atom&a,const Event&e,const Side&,int t,bool repeated,int,int){
  if(level&&repeated)return code;
  auto&v=map[target(a,t,level)];
  slot=-1;sum=0;
  if(v.key==255)return code=0;
  slot=v.base+compact(get8(a,v.key,e),v.layout);assert(slot>=0&&slot<bound);
  weight=v.weight;reads++;
  code=clamp(fix3::roundi(int64_t(weight)*state[slot].s*scale,16),-24,24);
  moves+=code!=0;
  return code;
 }
 void write(int row,int r,int y,bool live){
  if(slot<0)return;
  sum+=innovation(mode?r:row,y);
  if(!level||!live){
   auto&v=state[slot];v.put(sum);peak=max(peak,abs(int(v.s)));clipped+=abs(int(v.s))==127;
  }
 }
};
}
