#pragma once
#include "signal.h"
#include <limits>
#include <cassert>
inline int swapN(int s,int n){return n&1?tr(s,0):s;}
inline int twist(int i){constexpr int C[]={0,2,3,1};return C[i];}
inline int initstate(int phase,int n){return twist(swapN(phase,n));}
struct Trellis{
  // Each position is a row of the path read from high scan position to DC.
  struct Mark{int lab[4],prev[4];};
  static constexpr double big=1e80;
  struct Fit{double d=0,r=0,eff=big;vector<int> levels;int start=-1;};
  // Cost at a common support. The amplitude penalty is a diagnostic slope only.
  Fit best(const Head& b,const Item*y,bool compact,bool closed,double slope,const Scale&unit){
     int n=b.last+1,K=b.nz,Z=compact?K:n;
     vector<Mark> walk(n); Fit winner;
     for(int a=0;a<(closed?4:1);++a){
       array<double,4> value{};value.fill(big);value[a]=0;
       for(int j=n-1;j>=0;--j){
          if(!y[j].q&&compact)continue;
          array<double,4> v;v.fill(big);
          int x=abs(y[j].x);double q=x/unit.unit;
          for(int s=0;s<4;++s){
            if(value[s]>=big)continue;
            for(int p=0;p<(y[j].q?2:1);++p){
              int state=tr(s,p),level=0;double e=0;
              if(y[j].q){
                // Nonzero magnitudes in one parity class step by two.
                // Four nearby options allow for integer rounding and small offsets.
                int base=max(p?1:2,p+2*int(floor((q+(s&1)-slope*.25-2*p)*.25)));
                double minval=big;
                for(int k=max(p?1:2,base-2);k<=base+4;k+=2){
                  int h=rec(s,k);if(h>32767)continue;
                  double err=(x-unit(h))/unit.unit;
                  double z=err*err+slope*(k-1);
                  if(z<minval){minval=z;level=k;}
                }
                e=minval;
              }
              if(value[s]+e<v[state]){v[state]=value[s]+e;walk[j].prev[state]=s;walk[j].lab[state]=level;}
            }
          }
          value=v;
       }
       int last=closed?swapN(twist(a),Z):int(min_element(value.begin(),value.end())-value.begin());
       if(value[last]<winner.eff){
          winner.eff=value[last];winner.start=a;winner.levels.assign(n,0);
          for(int j=0;j<n;++j){
            if(!y[j].q&&compact)continue;
            int m=walk[j].lab[last];winner.levels[j]=m;
            last=walk[j].prev[last];
          }
          if(last!=a)throw runtime_error("start");
       }
     }
     int temp=0;
     for(int j=n-1;j>=0;--j)if(!compact||y[j].q)temp=tr(temp,winner.levels[j]);
     int s=closed?initstate(temp,Z):0;
     if(s!=winner.start)throw runtime_error("nonunique");
     for(int j=n-1;j>=0;--j){
        int v=winner.levels[j];
        if(!v&&compact)continue;
        if(int(v!=0)!=int(y[j].q!=0))throw runtime_error("support");
        if(v){double e=(abs(y[j].x)-unit(rec(s,v)))/unit.unit;
         winner.d+=e*e;winner.r+=v-1;}
        s=tr(s,v);
     }
     if(abs(winner.d+slope*winner.r-winner.eff)>1e-7*max(1.,winner.eff))throw runtime_error("price");
     return winner;
  }
};
