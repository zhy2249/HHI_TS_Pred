#pragma once
#include <bits/stdc++.h>
#include "E10Probability.h"
#include "../metadata/weights.h"
using namespace std;
inline void verify(bool b,const char* s){if(!b)throw runtime_error(s);}
struct Bank{
 int id=0,ref=0,b0=0,b1=0,c=0,scope=0;
 vector<int> sets[3];
 int value(unsigned raw,const uint8_t *a)const{
  int na=0,nb=-b0-(a[36]!=255?b1:0),nc=-c;
  if(a[0]!=255)for(auto t:sets[0])na+=cell[t][a[t]];
  for(auto t:sets[1])if(a[t]!=255)nb+=cell[t][a[t]];
  for(auto t:sets[2])nc+=cell[t][a[t]];
  if(ref==2)return e10::parallel(raw,nb);
  const int d=4*na+e10::floor2(1477*nb+512,10)+nc;
  return e10::oddsRow(raw,clamp(d+194,0,384)>>2);
 }
};
inline vector<Bank> methods(const string&f){
 ifstream s(f);vector<Bank> ans;
 for(Bank m;s>>m.id>>m.ref>>m.scope>>m.b0>>m.b1>>m.c;){
  int n;verify(bool(s>>n),"size");for(auto&v:m.sets)v.clear();
  for(int i=0;i<n;i++){int j;verify(bool(s>>j)&&j>=0&&j<82,"range");m.sets[j<20?0:j<52?1:2].push_back(j);}
  ans.push_back(m);
 }
 verify(s.eof()&&!ans.empty(),"profiles");return ans;
}
