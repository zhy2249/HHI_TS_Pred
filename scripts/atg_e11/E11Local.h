#pragma once
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
namespace E11Measure {
inline unsigned option=0;
struct Inputs{
 int width=0,height=0,skip=0,poc=-1;
 FILE *raw=nullptr,*out=nullptr;
 std::vector<unsigned char> samples;
 TransBuffer spectrum;
 Inputs(){
   const char *src=std::getenv("E11_RAW");
   if(!src)return;
   raw=std::fopen(src,"rb");out=std::fopen("moments.bin","wb");
   width=std::atoi(std::getenv("E11_W"));height=std::atoi(std::getenv("E11_H"));skip=std::atoi(std::getenv("E11_START"));
   if(!raw||!out||width<=0||height<=0||skip<0)std::abort();
   samples.resize(width*height);
 }
 void read(int p){
    if(p==poc)return;
    if(p<0||std::fseek(raw,1L*(p+skip)*width*height*3/2,SEEK_SET)!=0||
       std::fread(samples.data(),1,samples.size(),raw)!=samples.size())std::abort();
    poc=p;
 }
};
inline void observe(TrQuant&tr,TransformUnit&tu,const CPelBuf&pred,const CPelBuf&decoded,
                    const QpParam&qp,const std::vector<Pel>&lut,bool orgCurve,bool predCurve,int intra){
 static Inputs a;
 if(!a.out)return;
 const auto &s=*tu.cs->slice;
 const CompID c=COMP_Y;
 const auto &b=tu.blocks[c];
 const int w=b.width,h=b.height;
 if(tu.mtsIdx[c]!=MtsType::DCT2_DCT2||w<4||h<4||w>32||h>32||s.m_depQuantEnabledIdc!=1||
    tu.lastPos[c]<0||TU::getNstIdx(tu,c)||s.m_sps->m_bitDepths[ChannelType::LUMA]!=10)return;
 if(b.x+w>a.width||b.y+h>a.height||int(tu.cs->pps->m_picWidthInLumaSamples)!=a.width)return;
 a.read(s.m_poc);Pel org[1024];Pel work[1024];
 int64_t sse=0;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int v=4*a.samples[(b.y+y)*a.width+b.x+x];
    int p=pred.at(x,y);
    int d=(orgCurve?lut[v]:v)-(predCurve?lut[std::clamp(p,0,1023)]:p);
    org[y*w+x]=Pel(d);
    int r=d-int(decoded.at(x,y));sse+=int64_t(r)*r;
 }

 const int modes[8]={0,1,2,3,5,6,7,15};
 int64_t metrics[14]={s.m_poc,intra,w,h,sse,int64_t(w*h)};
 for(unsigned k=0;k<8;k++){
   option=modes[k];
   PelBuf rec(work,b);
   tr.invTransformNxN(tu,c,rec,qp,false);
   option=0;
   int64_t alt=0;
   for(int j=0;j<w*h;++j){
      const int64_t v=int(org[j])-int(work[j]);alt+=v*v;
      if(!k&&work[j]!=decoded.at(j%w,j/w))std::abort();
   }
   metrics[k+6]=alt;
 }
 if(std::fwrite(metrics,sizeof(metrics),1,a.out)!=1)std::abort();
}
}
