#pragma once
#include "CommonLib/UnitTools.h"
#include "CommonLib/ContextModelling.h"
#include <array>
#include <algorithm>
namespace refinement {
using Words=std::array<uint8_t,48>;
inline unsigned logpart(unsigned x){return x?32-__builtin_clz(x):0u;}
inline uint8_t fit(unsigned x){return uint8_t(std::min(x,255u));}
// Only previously transmitted coordinates of the same transform unit are visible.
struct Spectrum{
 Words a{};
 unsigned last[3]{};
 void fresh(){a={};last[0]=last[1]=last[2]=0;}
 void expose(const TransformUnit&tu,CompID id,unsigned stage){
    a={};
    auto&cu=*tu.cu;auto&b=tu.blocks[id];
    a[0]=logpart(b.width);a[1]=logpart(b.height);a[2]=a[0]+a[1];a[3]=tu.jointCbCr;
    a[4]=unsigned(tu.depth);a[5]=cu.sbtInfo;
    a[6]=stage>=8?TU::getNstIdx(tu,id):0;
    a[7]=stage==10?unsigned(tu.mtsIdx[id]):0;
    a[8]=unsigned(cu.qp+64);a[9]=unsigned(CU::isIntra(cu))+(CU::isIntra(cu)?2*unsigned(cu.mipFlag):0);
    a[10]=unsigned(cu.skip)+2*unsigned(cu.mergeFlag)+4*unsigned(cu.affine);
    a[11]=cu.qtDepth;
    for(int j=0;j<3;j++){a[12+j]=logpart(last[j]);a[15+j]=fit(last[j]);}
    a[18]=a[12]+a[13]+a[14];a[19]=std::max(a[13],a[14]);
    a[20]=32+a[2]-a[12];a[21]=32+a[13]-a[14];a[22]=32+a[12]-a[19];a[23]=stage;
    if(stage==10){
       auto b0=tu.getCoeffs(id);
       unsigned count=0,peak=0,mass=0,X=0,Y=0,ox=0,oy=0,shape=0;
       for(int j=0;j<std::min(4,int(b.height));j++)for(int i=0;i<std::min(4,int(b.width));i++){
           unsigned t=unsigned(std::abs(b0.at(i,j)));count+=bool(t);mass+=t;
           if(t>peak){ox=i;oy=j;peak=t;}
           if(t)shape|=1u<<(i+j);
           X+=i*t;Y+=j*t;
           if(i+j<=2)a[24+3*j-j*(j-1)/2+i]=fit(t);
       }
       a[30]=logpart(peak);a[31]=logpart(mass);a[32]=count;a[33]=fit(peak);
       a[34]=fit(mass);a[35]=fit(mass-peak);a[36]=fit(mass-std::abs(b0.at(0,0)));
       a[37]=64*peak/(mass+1);a[38]=shape;a[39]=4*oy+ox;
       a[40]=fit(X);a[41]=fit(Y);a[42]=ox+oy;a[43]=fit(X+Y);
       a[44]=unsigned(X>Y);a[45]=fit(peak/(count+1));
       a[46]=fit(mass/(count+1));a[47]=fit(64*std::abs(b0.at(0,0))/(mass+1));
    }
 }
 // Same causal stencil as sigCtxIdAbs. In-pass levels above GTN_LEVEL
 // must be folded to the observed stopping threshold and its parity.
 void inspect(CoeffCodingContext &c,const TCoeff*q,int s,int budget){
   auto trim=[](TCoeff v){const int u=std::abs(v);return std::min(int(GTN_LEVEL)+(u&1),u);};
   unsigned x=c.posX(s),y=c.posY(s),w=c.width(),h=c.height();
   int v[5]{};
   if(c.nstIdx()){
      for(int j=0;j<5&&s+1+j<=c.scanPosLast();j++)v[j]=trim(q[c.blockPos(s+1+j)]);
   }else{
      auto p=q+y*w+x;
      if(x+1<w)v[0]=trim(p[1]);
      if(y+1<h)v[1]=trim(p[w]);
      if(x+2<w)v[2]=trim(p[2]);
      if(y+2<h)v[3]=trim(p[2*w]);
      if(x+1<w&&y+1<h)v[4]=trim(p[1+w]);
   }
   int mask=0,high=0,mass=0,r=0,odd=0;
   for(int j=0;j<5;j++){
       a[24+j]=v[j];high=std::max(high,v[j]);mask|=(v[j]>0)<<j;mass+=v[j];r+=v[j]>=2;odd+=v[j]&1;
   }
   a[29]=high;a[30]=mask;a[31]=mass-high;a[32]=r;a[33]=odd;a[34]=mass;
   a[35]=v[0]+v[1];a[36]=v[2]+v[3]+v[4];a[37]=std::max(v[0],v[1]);
   a[38]=32+v[0]+v[2]-v[1]-v[3];a[39]=std::min(v[0],v[1]);
   a[40]=32+2*a[35]-a[36];a[41]=std::abs(v[0]-v[1]);a[42]=std::abs(v[2]-v[3]);
   a[43]=x>y?v[0]+v[2]:v[1]+v[3];a[44]=fit(unsigned(budget));
   a[45]=fit(unsigned(budget)/(s+1));a[46]=logpart(budget);a[47]=mask&3;
 }
};
}

