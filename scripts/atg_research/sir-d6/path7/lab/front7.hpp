#pragma once
#include "pool7.hpp"
namespace path7{
struct EdgeMini{
 unsigned x=0,y=0,w=0,h=0,channel=0;
 explicit EdgeMini()=default;
 explicit EdgeMini(const Spot&p):x(p.x),y(p.y),w(p.w),h(p.h),channel(p.channel){}
};
struct Ref7{int index=-1;uint16_t stop=0;};
struct EdgeCache{
 vector<Ref7>north[2];array<Ref7,32>west[2]{};
 int row[2]{-1,-1};
 int last=-1;
 EdgeMini prev;
 void reset(int width){
  last=-1;prev=EdgeMini{};
  for(int c=0;c<2;c++){row[c]=-1;north[c].assign((width+3)/4+32,{});west[c].fill({});}
 }
 bool fill(const EdgeMini&u)const{
  return prev.w && !(u.w&&prev.channel==u.channel&&prev.x<=u.x&&prev.y<=u.y&&prev.x+prev.w>=u.x+u.w&&prev.y+prev.h>=u.y+u.h&&prev.w*prev.h>u.w*u.h);
 }
 pair<int,int> visit(const EdgeMini&u,int index){
  if(fill(u)){
   int c=prev.channel,s=2-c;
   Ref7 z{last,uint16_t(prev.x+prev.w)};
   for(unsigned y=prev.y>>s;y<(prev.y+prev.h)>>s;y++)west[c][y%32]=z;
   z.stop=uint16_t(prev.y+prev.h);
   for(unsigned x=prev.x>>s;x<(prev.x+prev.w)>>s;x++)north[c].at(x)=z;
  }
  prev=u;last=index;
  if(!u.w)return {-1,-1};
  int c=u.channel,s=2-c;
  assert(!((u.x|u.y|u.w|u.h)&((1<<s)-1)));
  int b=u.y>>(s+5);
  if(row[c]!=b){west[c].fill({});row[c]=b;}
  auto L=west[c][((u.y+u.h/2)>>s)%32],T=north[c].at((u.x+u.w/2)>>s);
  return {L.stop==u.x?L.index:-1,T.stop==u.y?T.index:-1};
 }
};
struct Cut{
 int8_t b[Tasks][2][4]{},w[Tasks][4]{};
 U shift[Tasks]{};
 void build(){
  auto x=get7<Base7>("path7/work/basis7.s8",V);
  auto y=get7<Head7>("path7/work/out7q.s8",Types);
  auto s=get7<U>("path7/work/out7q.u8",Types*Tasks);
  constexpr int j=2*24+2*4+2;
  for(int t=0;t<Tasks;t++){
   shift[t]=s[j*Tasks+t];
   for(int k=0;k<4;k++){
    b[t][0][k]=x[2].w[t][k];b[t][1][k]=x[2].w[t+2*Tasks][k];
    w[t][k]=y[j].v[t][k];assert(w[t][k]==y[j].v[t][K+k]);
   }
  }
 }
};
static_assert(sizeof(Cut)==637);
struct Word7{int8_t x[4]{};};
struct Trace7{
 int g=0,n=0,minor=0;
 int64_t h=0;
 void add(int r,int y){
  int u=r==512?512:2*r+1;
  g+=1024*y-u;n++;minor+=min(u,1024-u);h+=u*(1024-u);
 }
 int feature(int mode)const{
  if(mode==0)return clamp(Pool7::rn(int64_t(g)*16384,h+1048576),-48,48);
  if(mode==1)return clamp(fix3::roundi(g,len(1024+minor)-5),-48,48);
  if(mode==2)return clamp(fix3::roundi(g,len(4+n)+3),-48,48);
  if(mode==3)return clamp(fix3::roundi(g,6),-48,48);
  if(mode==4)return clamp(fix3::roundi(g,len(1024+abs(g))-5),-48,48);
  return 0;
 }
};
struct Pooler{
 Trace7 feat[Tasks]{};int list[Tasks],n=0;
 void push(int t,int r,int y){
  if(!feat[t].n)list[n++]=t;
  feat[t].add(r,y);
 }
 Word7 emit(const Cut&a,int mode){
  int tmp[4]{};Word7 code;
  for(int j=0;j<n;j++){
   int t=list[j],g=feat[t].feature(mode);
   for(int k=0;k<4;k++)tmp[k]+=16*a.b[t][0][k]+g*a.b[t][1][k];
   feat[t]={};
  }
  for(int k=0;k<4;k++)code.x[k]=clamp(fix3::roundi(tmp[k],7),-127,127);
  n=0;return code;
 }
};
struct Signal{
 int x[4]{};
 int cached[Tasks];unsigned age[Tasks]{},tick=0;
 void merge(const vector<Word7>&hist,int left,int above){
  tick++;for(int k=0;k<4;k++)x[k]=(left>=0?hist[left].x[k]:0)+(above>=0?hist[above].x[k]:0);
 }
 int value(const Cut&w,int t){
  if(age[t]!=tick){
   int y=0;for(int k=0;k<4;k++)y+=w.w[t][k]*x[k];
   cached[t]=clamp(fix3::roundi(y,w.shift[t]),-48,48);age[t]=tick;
  }
  return cached[t];
 }
};
}
