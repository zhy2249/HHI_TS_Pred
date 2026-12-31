#pragma once
#include "signal.h"
#include <numeric>
#include <iostream>
#include <cmath>
using V=std::vector<double>;
static const V& dct(int n){
  static std::map<int,V> lib;
  auto&s=lib[n];if(s.empty()){
    s.resize(n*n);
    for(int y=0;y<n;y++)for(int j=0;j<n;j++)
      s[y*n+j]=cos(M_PI*y*(j+.5)/n)*sqrt((y?2.:1.)/n);
  }
  return s;
}
static V forward(const V& x,int w,int h,bool inv){
   V z(w*h),t(w*h);
   auto&W=dct(w);auto&H=dct(h);
   for(int i=0;i<h;i++)for(int a=0;a<w;a++)for(int b=0;b<w;b++)
     t[i*w+a]+=x[i*w+b]*(inv? W[b*w+a]:W[a*w+b]);
   for(int a=0;a<h;a++)for(int b=0;b<h;b++)for(int i=0;i<w;i++)
     z[a*w+i]+=t[b*w+i]*(inv? H[b*h+a]:H[a*h+b]);
   return z;
}
double dot(const V&x,const V&y){return inner_product(x.begin(),x.end(),y.begin(),0.);}
