#pragma once
#include <cstdint>
#include <algorithm>
namespace choice33{
constexpr bool check567(){
 const int spec[21]={2,2,2,2,1,1,1,1,1,1,50,50,50,5,5,5,5,1,1,1,1};
 for(int i=0;i<21;i++)if(e10::familyRoute[567][i]!=spec[i])return false;
 if(e10::providers[567]!=8||(e10::qFlags[567-455]|0x0263Fu)!=0xfefffu)return false;
 for(int i=0;i<8;i++)if(e10::taskBank[567-506][i]!=(i<4?16:35))return false;
 return true;
}
static_assert(check567());
struct Plan{unsigned role,bank,id;};
inline Plan classify(unsigned g,unsigned c,unsigned stage){
 if(g==12)return {31,0,0};
 if(g==13){
  unsigned j=stage<2?0:stage<4?stage-1:3;
  return {13+j,3,20+j};
 }
 if(g<=1){unsigned r=c<10?0:c<16?1:c<21?2:3;return {r,2,r};}
 if(g==10){
  unsigned j=c<750||(c>=1125&&c<1164)?0:c<789||c>=1164?1:2;
  return {10+j,3,200+j};
 }
 if(g==6||g==14){unsigned j=e10::qTwoTask(g,c);return {20+j,4,(j<4?64u:140u)+(j&3)};}
 if(g==2)return {4+c-25,1,g};
 if(g==9)return {c<170?7u:c<175?8u:9u,1,g};
 constexpr uint8_t task[20]={0,0,0,17,18,19,0,28,29,0,0,30,31,0,0,32,33,34,35,36};
 return {task[g],1,g};
}
template<class State,class Prob>inline unsigned score(const State&p,unsigned c,unsigned u,const Prob&m,unsigned&role){
 const unsigned g=e10::families[c];
 auto a=classify(g,c,p.a.kind);role=a.role;
 if(!a.bank)return 0x80008000u;
 if(a.bank==3)return p.nj3(a.id,g,c,u,m);
 if(a.bank==1)return p.additive(g,c,u,m);
 if(a.bank==2)return p.njThirty(a.id,c,u,m);
 return p.qTwo(a.id,c,u,m);
}
}
namespace choice33 {
template<class State,class Prob>inline unsigned byRange(const State&p,unsigned c,unsigned u,const Prob&m,unsigned&role){
 if((c>=179&&c<711)||(c>=837&&c<1103)){
  if(c<269||(c>=445&&c<535)||(c>=837&&c<927)){
   role=31;return 0x80008000u;
  }
  const unsigned level=std::clamp(int(p.a.kind)-1,0,3);
  role=13+level;
  return p.nj3(20+level,13,c,u,m);
 }
 return score(p,c,u,m,role);
}
}
