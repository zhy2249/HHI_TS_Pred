#pragma once
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include <algorithm>
#include <cmath>
namespace grid4{
constexpr int MODES=9;
struct Block{
 int w,h,n;
 void init(const TransformUnit&tu,const QpParam&qp){
   w=tu.blocks[COMP_Y].width;h=tu.blocks[COMP_Y].height;n=w*h;
   (void)qp;
 }
};
inline int roundDiv(int64_t v,int b){return int(v<0?-((-v+b/2)/b):(v+b/2)/b);}
inline int clip(int x){return std::clamp(x,-32768,32767);}
inline int scale(int mode){return mode==1?7:mode==2?9:mode==3?6:mode==4?10:8;}
inline void rotate(TCoeff*y,int m,const Block&b,bool inverse){
 int s=(m%2 ? 1:-1)*(inverse?-1:1),si=m<7?1448:627,co=m<7?1448:1892;
 for(int j=0;j<b.h-1;j+=2)for(int i=0;i<b.w-1;i+=2){
   int u=j*b.w+i+1,v=u+b.w-1;
   int a=y[u],t=y[v];y[u]=clip(roundDiv(co*a+si*s*t,2048));y[v]=clip(roundDiv(co*t-si*s*a,2048));
 }
}
inline double analysis(const TCoeff*src,TCoeff*y,int m,const Block&b){
 int a=scale(m);
 for(int i=0;i<b.n;i++)y[i]=clip(roundDiv(src[i]*8LL,a));
 if(m>=5)rotate(y,m,b,false);
 return a*a/64.;
}
inline void synthesis(TCoeff*y,int m,const Block&b){
 if(m<=0)return;
 int a=scale(m);
 if(m>=5)rotate(y,m,b,true);
 else for(int i=0;i<b.n;i++)y[i]=clip(roundDiv(y[i]*int64_t(a),8));
}
}
