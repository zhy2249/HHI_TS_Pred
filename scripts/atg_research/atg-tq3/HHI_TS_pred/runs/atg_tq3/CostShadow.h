#pragma once
#include "CellRecovery.h"
#include <cstdio>
#include <map>
#include <vector>
#include <tuple>
namespace checkR {
struct Unit{int ordinal; int32_t h[16];std::vector<int32_t> a;};
struct Shadow{
 std::map<std::tuple<int,int,int>,Unit> t;
 FILE*out;
 Shadow(){
   FILE*f=fopen("region.bin","rb");out=fopen("shadow.csv","w");
   if(!f||!out)abort();
   int n=0;Unit u;
   while(fread(u.h,4,16,f)==16){
     u.ordinal=n++;u.a.resize(size_t(7*u.h[3]*u.h[4]));
     if(fread(u.a.data(),4,u.a.size(),f)!=u.a.size())abort();
     t[{u.h[0],u.h[1],u.h[2]}]=u;
   }
   fclose(f);fprintf(out,"id,intra,lambda,bif,mode,D,raw\n");
 }
 Unit* chosen(const TransformUnit &tu,const QpParam&qp,const CPelBuf&res,bool intra,bool map,const std::vector<Pel>&lut){
    const CompArea&b=tu.blocks[COMP_Y];
    auto it=t.find({tu.cs->slice->m_poc,b.x,b.y}); if(it==t.end())return nullptr;
    auto&u=it->second;auto*h=u.h;
    if(h[3]!=int(b.width)||h[4]!=int(b.height)||h[5]!=qp.Qp(false)||h[8]!=intra)return nullptr;
    auto lev=tu.getCoeffs(COMP_Y);auto pre=tu.cs->getPredBuf(b);
    for(int y=0,i=0;y<h[4];++y)for(int x=0;x<h[3];++x,++i){
       if(u.a[7*i+3]!=lev.at(x,y)||u.a[7*i+2]!=res.at(x,y))return nullptr;
       int p=pre.at(x,y);if(map)p=lut[std::clamp(p,0,1023)];
       if(u.a[7*i+1]!=p)return nullptr;
    }
    return &u;
 }
 void emit(const Unit&u,int m,const CPelBuf&res,Distortion d,double lambda,bool bif){
   int64_t s=0;
   for(int y=0,i=0;y<u.h[4];y++)for(int x=0;x<u.h[3];x++,i++){
     int e=u.a[7*i]-std::clamp(u.a[7*i+1]+int(res.at(x,y)),0,1023);
     s+=e*e;
   }
   fprintf(out,"%d,%d,%.17g,%d,%d,%llu,%lld\n",u.ordinal,u.h[8],lambda,int(bif),m,(unsigned long long)d,(long long)s);
 }
};
inline thread_local int rule=0;
inline Shadow &observer(){static Shadow sh;return sh;}
}
