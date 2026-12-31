#pragma once
#include "allocation.h"
#include <cstdint>
#include <algorithm>
#include <array>
#include <vector>
#include <set>
#include <cassert>
#include <stdexcept>
namespace boundary {
using namespace std;
constexpr int digit[3]={0,5,-13};
inline int credit(int,int d,int z){return 128*z+7*d;}
inline int mark(int g,int d,int z){return 128*z-d*digit[g];}
inline int floorDiv(int a,int b){return a>=0?a/b:-((-a+b-1)/b);}
inline int ceilDiv(int a,int b){return -floorDiv(-a,b);}
inline int role(int s){return s==4?2:s&1;}
inline int update(int s,int m){return s==4?(m==0?4:(m&1)):(((s&1)<<1)^((s>>1)^(m&1)));}
inline int target(int n,int d){return -((7*d*n+64)/128);}
struct Pair{int z,b;};
// Meeting the upper endpoint must precede all occurrences of the lower one.
inline int choices(int d,int g,int cut,int phase,Pair*result){
    int x=cut+d*digit[g];int z=floorDiv(x,128);
    if(z*128!=x){result[0]={z,phase};return 1;}
    int n=0;
    if(phase!=2)result[n++]={z,1};
    if(phase!=0)result[n++]={z-1,2};
    return n;
}
inline vector<int> domain(int d){
    set<int> s;
    for(int r:digit){
        int lo=ceilDiv(-12*d-64+d*r,128),hi=floorDiv(6*d+127+d*r,128);
        for(int k=lo;k<=hi;k++)s.insert(128*k-d*r);
    }
    return {s.begin(),s.end()};
}
// Optional tighter catalog indexed by the upper bound on the number of unit levels.
inline vector<int> minimalCatalog(int d,int N){
  // Honor all possible orderings of interior roles in a tied residue class.
  if(N>96)return domain(d);
  set<int> all;
  for(int n=1;n<=N;n++)for(int e=0;e<=1;e++)for(int u=0;u<=n-e;u++){
     tq2d::Allocation a;a.count[0]=n-u-e;a.count[1]=u;a.count[2]=e;a.prepare(d);
     int c=-1000000;
     for(int g=0;g<3;g++)if(a.count[g]){
        int z=a.lower[g]+int(a.prior[g]>0);
        c=max(c,mark(g,d,z));
     }
     all.insert(c);
  }
  return {all.begin(),all.end()};
}
inline vector<int> project(int d,const vector<int>&u){
   tq2d::Allocation a;vector<int> z;
   for(int g:u)a.count[g]++;
   if(!u.empty()){a.prepare(d);for(int g:u)z.push_back(a.take(g));}
   return z;
}
inline bool accepted(int d,const vector<int>&role,const vector<int>&z,int c){
   int B=0,phase=0;
   for(size_t i=0;i<z.size();i++){
      Pair p[2];int n=choices(d,role[i],c,phase,p),s=-1;
      for(int j=0;j<n;j++)if(p[j].z==z[i])s=p[j].b;
      if(s<0)return false;
      phase=s;B+=credit(role[i],d,z[i]);
   }
   return phase!=0&&B>=-64&&B<=63;
}
}
