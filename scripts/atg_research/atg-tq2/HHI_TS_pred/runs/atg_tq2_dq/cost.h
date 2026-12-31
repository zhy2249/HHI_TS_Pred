#pragma once
#include "cycle.h"
using namespace std;
constexpr double HUGE_COST=1e90;
struct Fit{double cost=HUGE_COST,err=0;int nonzero=0,excess=0;int start=-1;};
struct Edge{int m;double e;};
// d = 0..2. Even positive, odd positive and zero alternatives have distinct paths.
struct Step{Edge mode[2][3];};
inline vector<Step> actions(const Item*q,int n,const Scale&sc,double slope){
  vector<Step> a(n);
  for(int j=0;j<n;++j){
    double v=abs(q[j].x),z=v/sc.unit;
    for(int s=0;s<2;++s){
      a[j].mode[s][0]={0,z*z};
      for(int p=0;p<=1;p++){
        int lo=p?1:2;
        int base=max(lo,p+2*int(floor((z+s-slope*.25-2*p)*.25)));
        auto &edge=a[j].mode[s][lo];
        double high=HUGE_COST;
        for(int k=max(lo,base-2);k<=base+4;k+=2){
          int v1=rec(s,k);if(v1>32767)continue;
          double e=(v-sc(v1))/sc.unit;
          double t=e*e+slope*(k-1);
          if(t<high){high=t;edge={k,e*e};}
        }
        if(high==HUGE_COST)throw runtime_error("large");
        // Certified lower bound for omitted magnitudes in each monotone parity series.
        for(int k:{base-4,base+6}){
          if(k<lo||rec(s,k)>32767)continue;
          double v0=(v-sc(rec(s,k)))/sc.unit;
          double lower=k<base?v0*v0:v0*v0+slope*(k-1);
          if((k<base?v0<0:v0>0)||lower+1e-9<high){
            for(int m=k;m>=lo&&rec(s,m)<=32767;m+=k<base?-2:2){
                double t1=(v-sc(rec(s,m)))/sc.unit;
                if(t1*t1+(m-1)*slope<high){high=t1*t1+(m-1)*slope;edge={m,t1*t1};}
                if((k<base?t1>=0:t1<=0)&&t1*t1>=high)break;
            }
          }
        }
      }
    }
  }
  return a;
}
