#pragma once
#include "base4.hpp"
namespace a4x {
constexpr int Tasks=49;
inline int region(const Atom&a){
 if(a.kind==1)return 48;
 return int(a.group);
}
constexpr int Dim=22;
const char* const titles[Dim]={"shape0","shape1","depth","quality","sector","count","line","flow","context","position","norm","lane","role","tier","prior","grade","diff","two","choice","sequence","packet","all"};
inline int value(const Atom&v,int i){
 if(i<12)return v.key[i];
 switch(i){
  case 12:return v.id%64;
  case 13:return v.band;
  case 14:return v.r>=512?31:v.r/8;
  case 15:return v.grade;
  case 16:return min(63,8*(int(v.grade)&7)+(int(v.band)>>1));
  case 17:return (v.key[1]&0x38)+(v.key[2]>>3);
  case 18:return (v.key[3]&7)+(v.key[4]&0x38);
  case 19:return (v.key[2]&0x38)+(v.key[8]&7);
  case 20:return (v.key[6]&0x38)+(v.key[7]&7);
  default:return 0;
 }
}
inline int key4(int u,int order){
 if(order==0)return 0;
 if(order==1)return ((u>>5)<<1)+((u>>2)&1);
 if(order==2)return ((u>>4)<<2)+((u>>1)&3);
 if(order==3)return u;
 if(order==4)return u&7;
 if(order==5)return u>>3;
 return u&15;
}
constexpr int capacities[7]={1,4,16,64,8,8,16};
struct Hint{
 int what,scale,layout;
};
inline int pulse4(int a,int shift){
 return clamp(fix3::roundi(a,shift),-16,16);
}
inline int push4(int a,int g,int n=9){
 return clamp(a+g-fix3::roundi(a,n),-32767,32767);
}
inline int innovation(int q,int y){
 return fix3::roundi(y*1024-(q==512?512:2*q+1),2);
}
inline bool start(const Event&e,const Side&s){
 return e.role==31||(e.role==13&&s.val[13]!=0);
}
inline bool done(int j,int y){return !y||j==7;}
}

