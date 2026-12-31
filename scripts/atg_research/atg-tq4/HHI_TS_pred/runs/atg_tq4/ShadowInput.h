#pragma once
#include "CommonLib/UnitTools.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/CodingStructure.h"
#include <cstdio>
#include <map>
#include <vector>
#include <tuple>
namespace tq3r{
inline bool applies(const TransformUnit&tu,CompID c,const QpParam&qp){
 auto&b=tu.blocks[c];
 return c==COMP_Y&&tu.cs->slice->m_poc==0&&tu.mtsIdx[c]!=MtsType::SKIP&&qp.Qp(false)>0&&b.width<=32&&b.height<=32;
}
}
namespace checkR{
struct Unit{ int h[11],N;std::vector<int> a;std::vector<Pel> cand;};
struct Shadow{
 std::map<std::pair<int,int>,Unit> units;
 FILE*out;
 Shadow(){
    FILE*f=fopen("record.bin","rb");FILE*t=fopen("sizes","r");out=fopen("shadow.csv","w");
    if(!f||!t||!out)abort();
    fprintf(out,"id,intra,lambda,bif,mode,D,raw\n");
    Unit z;
    while(fread(z.h,sizeof(z.h),1,f)==1){
       if(fscanf(t,"%d",&z.N)!=1)abort();
       int n=z.h[4]*z.h[5];if(n>1024||n<16||z.N>37||z.N<1)abort();
       z.a.resize(4*n);z.cand.resize(z.N*n);
       if(fread(z.a.data(),sizeof(int),4*n,f)!=size_t(4*n))abort();
       if(fread(z.cand.data(),sizeof(Pel),z.N*n,f)!=size_t(z.N*n))abort();
       for(int i=0;i<n;i++)if(z.a[4*i+2]!=z.cand[i])abort();
       if(z.N>1)units[{z.h[2],z.h[3]}]=z;
    }
    if(!feof(f))abort();
    fclose(f);fclose(t);
 }
 Unit* chosen(const TransformUnit&tu,const QpParam&qp,const CPelBuf&res,bool intra,bool map,const std::vector<Pel>&lut){
    auto&b=tu.blocks[COMP_Y];auto it=units.find({b.x,b.y});if(it==units.end())return nullptr;
    Unit&u=it->second;
    if(int(b.width)!=u.h[4]||int(b.height)!=u.h[5]||qp.Qp(false)!=u.h[6]||int(intra)!=u.h[8]||int(tu.mtsIdx[COMP_Y])!=u.h[9])return nullptr;
    auto q=tu.getCoeffs(COMP_Y);auto p=tu.cs->getPredBuf(b);
    for(int y=0,i=0;y<u.h[5];y++)for(int x=0;x<u.h[4];x++,i++){
       int v=p.at(x,y);if(map)v=lut[std::clamp(v,0,1023)];
       if(q.at(x,y)!=u.a[4*i]||v!=u.a[4*i+1]||res.at(x,y)!=u.a[4*i+2])return nullptr;
    }
    return &u;
 }
 void emit(const Unit&u,int m,const CPelBuf&res,Distortion d,double lambda,bool bif){
    int64_t s=0;
    for(int y=0,i=0;y<u.h[5];y++)for(int x=0;x<u.h[4];x++,i++){
       int e=u.a[4*i+3]-std::clamp(u.a[4*i+1]+int(res.at(x,y)),0,1023);s+=e*e;
    }
    fprintf(out,"%d,%d,%.17g,%d,%d,%llu,%lld\n",u.h[0],u.h[8],lambda,int(bif),m,(unsigned long long)d,(long long)s);
 }
};
inline Shadow&observer(){static Shadow t;return t;}
}
