#pragma once
#include <bits/stdc++.h>
#include "E10Probability.h"
#include "../metadata/score.inc"
using namespace std;
inline void validate(bool p,const char*w){if(!p)throw runtime_error(w);}
struct N1Event{uint16_t code,raw,ref[3];uint8_t key[82];};
static_assert(sizeof(N1Event)==92);
inline int tag(unsigned id){return id<10?0:id<16?1:id<21?2:3;}
struct Bank{
 int id,task,kind,b0,b1,bc;vector<int> ax,bx,cx;
 int score(const N1Event&e,int& count)const{
   if(kind==0){count=0;return e.raw;}
   const uint8_t*x=e.key;bool inter=x[0]!=255,wide=x[task?28:36]!=255;
   int a=0,b=-b0-(wide?b1:0),c=-bc;
   count=int(cx.size());
   for(int i:cx)c+=val[i][x[legacy_slot[i]]];
   if(inter){
    count+=int(ax.size());
    for(int i:ax)a+=val[i][x[legacy_slot[i]]];
   }
   for(int i:bx){const auto h=x[legacy_slot[i]];if(h!=255){b+=val[i][h];count++;}}
   if(kind==2)return e10::parallel(e.raw,b);
   int d=c+4*a+e10::floor2(1477*b+512,10);
   return e10::oddsRow(e.raw,clamp(d+194,0,384)>>2);
 }
};
inline vector<Bank> loadBanks(const char*name){
 ifstream f(name);
 vector<Bank> v;
 for(Bank a;f>>a.id>>a.task>>a.kind>>a.b0>>a.b1>>a.bc;){
   validate(a.id==int(v.size())&&a.task>=0&&a.task<4,"bank");
   a.ax.clear();a.bx.clear();a.cx.clear();
   int n;validate(bool(f>>n)&&n>=0,"n");
   for(int j=0;j<n;j++){int i;validate(bool(f>>i)&&i>=0&&i<144,"id");(i<40?a.ax:i<88?a.bx:a.cx).push_back(i);}
   v.push_back(a);
 }
 validate(!v.empty()&&f.eof(),"list");return v;
}
