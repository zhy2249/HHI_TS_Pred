#pragma once
#include "trim.hpp"
namespace edge7{
using namespace d6;
using Spot=node5::Position;
constexpr int size7=49;
struct Map{
 int8_t b[size7][2][4],w[size7][4];U shift[size7];
 void load(const string&root,uint64_t stamp=0){
  ifstream f(root+"/path7/work/Edge4.int",ios::binary);
  f.read((char*)this,sizeof(*this));if(!f||f.peek()!=EOF)throw runtime_error("missing path parameters");
  uint64_t h=0;for(unsigned i=0;i<sizeof(*this);i++)h=h*65599+reinterpret_cast<U*>(this)[i];
  if(stamp&&stamp!=h)throw runtime_error("edge weights changed");
  for(auto r:shift)if(r<4||r>15)throw runtime_error("bad edge exponent");
 }
};
static_assert(sizeof(Map)==637);
struct Where{
 unsigned x=0,y=0,w=0,h=0,ch=0;
 void project(const Spot&u){x=u.x;y=u.y;w=u.w;h=u.h;ch=u.channel;}
 bool covers(const Spot&u)const{
  return u.w&&u.channel==ch&&x<=u.x&&y<=u.y&&x+w>=u.x+u.w&&y+h>=u.y+u.h&&w*h>u.w*u.h;
 }
};
struct Edge{
 int8_t word[4]{};
 uint16_t stop=0;
};
static_assert(sizeof(Edge)==6);
struct Storage{
 Edge west[2][32]{};
 vector<Edge>north[2];int strip[2]{-1,-1};Where pos;
 int sum[size7]{};uint16_t count[size7]{};U used[size7]{},n=0;
 int8_t head[size7]{};
 int merged[4]{};
 void reset(int width){
  pos={};strip[0]=strip[1]=-1;
  for(int t=0;t<2;t++){north[t].assign((width+3)/4+32,Edge{});fill_n(west[t],32,Edge{});}
  n=0;fill_n(sum,size7,0);fill_n(count,size7,0);
 }
 template<int Rule>inline void push(int t,int r,int y){
  if(!pos.w)return;
  if(!count[t]){used[n++]=U(t);}
  if(count[t]==65535)return;
  count[t]++;
  int p=r==512?512:2*r+1;
  sum[t]+=1024*y-p;
 }
 template<int Rule> inline int scale(int t)const{
  int u=sum[t];
  int a=Rule==0?fix3::roundi(u,3+len(count[t]+4)):
        Rule==1?fix3::roundi(u,len(1024+abs(u))-5):
        Rule==2?fix3::roundi(u,6):0;
  return clamp(a,-48,48);
 }
 template<int Rule>void begin(const Spot&u,const Map&p){
  if(pos.w&&n&&!pos.covers(u)){
   int tmp[4]{};
   for(int j=0;j<n;j++){
    int t=used[j],g=scale<Rule>(t);
    for(int r=0;r<4;r++)tmp[r]+=16*p.b[t][0][r]+g*p.b[t][1][r];
   }
   Edge a{};for(int k=0;k<4;k++)a.word[k]=clamp(fix3::roundi(tmp[k],7),-127,127);
   unsigned c=pos.ch,s=2-c;
   a.stop=uint16_t(pos.x+pos.w);
   for(unsigned y=pos.y>>s;y<(pos.y+pos.h)>>s;y++)west[c][y%32]=a;
   a.stop=uint16_t(pos.y+pos.h);
   for(unsigned x=pos.x>>s;x<(pos.x+pos.w)>>s;x++)north[c][x]=a;
  }
  for(int j=0;j<n;j++){sum[used[j]]=0;count[used[j]]=0;}n=0;
  pos.project(u);if(!u.w)return;
  unsigned c=pos.ch,s=2-c;
  if(c>1||((pos.x+pos.w-1)>>s)>=north[c].size()||pos.x+pos.w>=65536||pos.y+pos.h>=65536||
     ((pos.w|pos.h|pos.x|pos.y)&((1u<<s)-1)))throw runtime_error("invalid edge geometry");
  int band=pos.y>>(s+5);
  if(strip[c]!=band){strip[c]=band;fill_n(west[c],32,Edge{});}
  auto&l=west[c][((u.y+u.h/2)>>s)%32];auto&t=north[c][(u.x+u.w/2)>>s];
  for(int k=0;k<4;k++)merged[k]=(l.stop==pos.x?l.word[k]:0)+(t.stop==pos.y?t.word[k]:0);
 }
 inline int read(int t,const Map&p){
  if(!pos.w)return 0;
  if(!count[t]){
   int d=0;for(int k=0;k<4;k++)d+=merged[k]*p.w[t][k];
   head[t]=int8_t(clamp(fix3::roundi(d,p.shift[t]),-48,48));
  }
  return head[t];
 }
};
}
