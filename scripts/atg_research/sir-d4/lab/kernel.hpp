#pragma once
#include "scores.hpp"
constexpr int horizons[3]={3,7,11};
constexpr int dimensions=3*33;
inline int sr(int a,int h){return (a<0?-1:1)*((abs(a)+(1<<(h-1)))>>h);}
struct Memory0{
 int a[3]{};
 void inc(int err){
  for(int i=0;i<3;i++)a[i]=clamp(a[i]-sr(a[i],horizons[i])+err,-65535,65535);
 }
};
struct View0{
 int pid[15]{},sign[15]{};
};
struct System0{
 Memory0 active[15][1363]{},coarse[9]{},chance[9]{};
 void reset(){memset(active,0,sizeof(active));memset(coarse,0,sizeof(coarse));memset(chance,0,sizeof(chance));}
 View0 key(const Record&e,const Bus&b)const{
  int t=e.task,g=dir0[t],c=e.t&2047,v=e.b,s=turn(v-int(e.r));
  int area=min(7,(int(e.lw)+e.lh)/2),phase=e.phase%16,mode=e.mode%4,sz=clamp(int(e.lw)-e.lh+2,0,4),a=e.skip%3;
  const auto&h=b.h[0];
  return View0{{c,t,8*t+area,4*t+mode,8*t+s,8*t+(v>>6),t,t,16*t+(h.role%16),8*t+h.sign(),t*8+(b.history&7),
      16*t+phase,5*t+sz,g*8+area,g*3+a},
       {1,1,1,1,1,1,v<256?-1:1,v>e.r?1:v<e.r?-1:0,1,1,1,1,1,1,1}};
 }
 inline int value(const View0&r,int index,const Record &e)const{
  int k=index/3,alpha=index%3;
  if(k<15)return active[k][r.pid[k]].a[alpha]*r.sign[k];
  if(k<24)return coarse[k-15].a[alpha];
  // The remaining nine slots propagate signed reliability from every direction.
  return chance[k-24].a[alpha]*(e.b<256?-1:1);
 }
 inline void update(const Record&e,const View0&r){
  int g=dir0[e.task],res=(e.t>>11)*1024-2*int(e.b)-1;
  for(int j=0;j<15;j++)active[j][r.pid[j]].inc(res*r.sign[j]);
  coarse[g].inc(res);
  chance[g].inc(res*(e.b<256?-1:1));
 }
};
inline int scaled(int d,int n){return sr(d*n,4);}
inline int close0(int value){return clamp(value,-36,36);}

