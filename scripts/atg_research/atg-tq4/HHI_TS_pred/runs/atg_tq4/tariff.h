#pragma once
#include "CommonLib/RdCost.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include <cstdio>
#include <vector>
#include <cmath>
namespace tq3 {
struct Row{int qp;double rd,plain,dq,wY,wU,wV;unsigned long long count;};
struct Trace{
  RdCost* rd=nullptr;
  unsigned id=0;
  int poc=0;
  std::vector<Row> cache;
  FILE *f=nullptr,*winner=nullptr;
  void begin(CodingStructure&cs,unsigned c,RdCost*r){
    if(!f){
       f=fopen("prices.csv","w");winner=fopen("ctus.csv","w");if(!f||!winner)abort();
       fprintf(f,"poc,ctu,qp,rd,plain,dq,wY,wU,wV,visits\n");
       fprintf(winner,"poc,ctu,side,rd,plain,x,y,w,h,frac,dist,stored,basecost,adjcost,db,cus,tus\n");
    }
    cache.clear();id=c;poc=cs.slice->m_poc;rd=r;
  }
  void see(const TransformUnit &tu,int qp,double dq){
     if(!rd)return;
     if(poc!=tu.cs->slice->m_poc)abort();
     double yy=rd->getDistortionWeight(COMP_Y),uu=rd->getDistortionWeight(COMP_Cb),vv=rd->getDistortionWeight(COMP_Cr);
     double r=rd->getLambda(false),p=rd->getLambda(true);
     for(auto&v:cache)if(v.qp==qp&&v.rd==r&&v.plain==p&&v.dq==dq&&v.wY==yy&&v.wU==uu&&v.wV==vv){++v.count;return;}
     cache.push_back({qp,r,p,dq,yy,uu,vv,1});
     if(std::abs(rd->calcRdCost(1<<SCALE_BITS,77,false)/(1<<SCALE_BITS)-(1+77/r))>1.e-8||
        std::abs(rd->calcRdCost(0,133,true)/(1<<SCALE_BITS)-133/p)>1.e-8)abort();
  }
  void chosen(const CodingStructure &cs,int side){
    auto area=cs.area.Y();
    fprintf(winner,"%d,%u,%d,%.17g,%.17g,%d,%d,%u,%u,%llu,%llu,%.17g,%.17g,%.17g,%.17g,%zu,%zu\n",
            poc,id,side,rd->getLambda(false),rd->getLambda(true),area.x,area.y,area.width,area.height,
            (unsigned long long)cs.fracBits,(unsigned long long)cs.dist,cs.cost,
            rd->calcRdCost(cs.fracBits,cs.dist,true),rd->calcRdCost(cs.fracBits,cs.dist,false),
            cs.costDbOffset,cs.cus.size(),cs.tus.size());
  }
  void done(){
    for(auto &v:cache)fprintf(f,"%d,%u,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%llu\n",
                   poc,id,v.qp,v.rd,v.plain,v.dq,v.wY,v.wU,v.wV,v.count);
    fflush(f);fflush(winner);rd=nullptr;
  }
};
inline thread_local Trace prices{};
}
