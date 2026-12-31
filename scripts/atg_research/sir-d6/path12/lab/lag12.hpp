#pragma once
#include <cstdint>
#include <algorithm>
#include <cstdlib>
#include <cstring>
namespace lagpulse{
constexpr int dx[12]={1,0,1,1,2,0,2,2,1,1,2,2};
constexpr int dy[12]={0,1,1,-1,0,2,1,-1,2,-2,2,-2};
inline int polarity(int v){return (v>0)-(v<0);}
struct Input12{uint8_t x,y,m,slot;};
struct Prior12{
 int16_t w[4][6][2]{};
};
struct Acc12{
 int count=0,power=0,s=0,m=0;
};
template<int Bits>struct Grid12{
 static_assert(Bits>=8&&Bits<=14);
 enum{N=1<<Bits};
 uint16_t row[N]{};
 int age=0;
 void clear(){
  age=(age+1024)&65535;
  if(!age){std::memset(row,0,sizeof row);age=1024;}
 }
 static inline unsigned key(int x,int y){return unsigned(Bits==14?x+128*y:x-16*y)&(N-1);}
 inline int fetch(int x,int y)const{
  int v=row[key(x,y)];int ref=age+8*y;
  return (unsigned(y)<128&&(v&65528)==ref)?(v&7)-3:0;
 }
 inline void put(int x,int y,int sign){row[key(x,y)]=uint16_t(age+8*y+3+sign);}
};
template<int D,int Bits>struct Model12{
 Grid12<Bits> grid;
 Acc12 value[D]{};
 Input12 cur{};int8_t signs[D]{},levels[D]{};uint8_t cnt[D]{},mass[D]{};
 void reset(){grid.clear();std::fill_n(value,D,Acc12{});}
 inline int predict(Input12 q,const Prior12&table){
  cur=q;int z=0;
  for(int i=0;i<D;i++){
   int u=grid.fetch(q.x+dx[i],q.y+dy[i]),v=grid.fetch(q.x-dx[i],q.y-dy[i]);
   cnt[i]=int(u!=0)+int(v!=0);if(!cnt[i])continue;
   auto&a=value[i];
   int m=q.m;signs[i]=int8_t(polarity(u)+polarity(v));levels[i]=int8_t(m*(u+v));mass[i]=uint8_t(m*m*(u*u+v*v));
   auto&r=table.w[q.slot][i<4?i:i<6?4:5];
   if(a.count){
    int t=fix3::approx(a.s,a.count+8),b=fix3::approx(a.m,a.power+32);
    z+=r[0]*t*signs[i]+r[1]*b*levels[i];
   }
  }
  return code3(512,-std::clamp(fix3::roundi(z,14),-48,48));
 }
 inline void commit(int y){
  int s=1-2*y;
  for(int i=0;i<D;i++)if(cnt[i]){
   auto&a=value[i];a.s+=s*signs[i];a.m+=s*levels[i];a.count+=cnt[i];a.power+=mass[i];
  }
  grid.put(cur.x,cur.y,cur.m*s);
 }
};
}
