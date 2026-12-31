#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/Contexts.h"
#include <map>
#include <set>
#include <array>
#include <cstdio>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <tuple>
namespace ret {
using Word=std::vector<TCoeff>;
using Score=int64_t;
constexpr Score absent=Score(1)<<50;
inline void require(bool b,int n){if(!b){fprintf(stderr,"Retention diagnostic invariant %d\n",n);fflush(stderr);std::abort();}}
struct Edge{
 int j,to,from,a,kind,rem,rice;
 Score cost,gap;
};
struct Cand{
 int mode=0,end=-1,j=-1,state=-1,kind=-1,prev=-1,mag=-1,from=-1,rank=0,rem=-1,rice=-1;
 Score gap=0,surplus=0;
 Word q;
};
struct Unit{
 int h[16],id=-1;
 std::vector<int32_t> data;
 int n() const{return h[3]*h[4];}
};
struct Snapshot{
 Ctx ctx{static_cast<const BinProbModel_Std*>(nullptr)};
 double lambda=0;
 Word x;
 Unit*u=nullptr;
};
struct Tap{
 std::map<std::tuple<int,int,int>,Unit> m;
 Snapshot snap;
 int serial=0;
 FILE* f=nullptr;
 FILE* logs=nullptr;
 Tap(){
  FILE*a=fopen("region.bin","rb");require(a!=nullptr,10);
  int i=0;Unit u;
  while(fread(u.h,sizeof(u.h),1,a)==1){
    u.id=i++;u.data.resize(size_t(u.n())*7);
    require(fread(u.data.data(),sizeof(int32_t),u.data.size(),a)==u.data.size(),11);
    require(m.emplace(std::make_tuple(u.h[0],u.h[1],u.h[2]),u).second,12);
  }
  fclose(a);
  f=fopen("paths.csv","w");logs=fopen("visits.csv","w");require(f&&logs,13);
  fprintf(f,"visit,id,mode,end,j,state,kind,prev,mag,from,rank,gap,surplus,rem,rice,L,K,dnz,hamming,firstdiff,lastdiff,signChanges,raw,dist,bits,hash\n");
  fprintf(logs,"visit,id,poc,x,y,w,h,type,intra,qp,L,K,lambda,bif,first,nEdges,losers,splices,forces,accepted,invalid,sourceDiff,originalEnd\n");
 }
 void notice(TransformUnit&tu,const QpParam&qp,const TCoeff*q,const TCoeff*src,const Ctx&ctx,double lam){
   snap.u=nullptr;
   const auto&b=tu.blocks[COMP_Y];
   auto it=m.find({tu.cs->slice->m_poc,b.x,b.y});if(it==m.end())return;
   Unit&u=it->second;
   if(int(b.width)!=u.h[3]||int(b.height)!=u.h[4]||int(tu.mtsIdx[COMP_Y])!=u.h[15]||
     u.h[5]!=qp.Qp(false)||u.h[6]!=tu.lastPos[COMP_Y])return;
   for(int i=0;i<u.n();i++)if(q[i]!=u.data[7*i+3])return;
   snap.u=&u;snap.x.assign(src,src+u.n());snap.ctx=ctx;snap.lambda=lam;
 }
 bool matched(TransformUnit&tu,const CPelBuf&res,const QpParam&qp,bool intra,bool map,const std::vector<Pel>&lut){
    Unit*u=snap.u;if(!u)return false;
    auto&b=tu.blocks[COMP_Y];auto q=tu.getCoeffs(COMP_Y);auto p=tu.cs->getPredBuf(b);
    if(tu.cs->slice->m_poc!=u->h[0]||b.x!=u->h[1]||b.y!=u->h[2]||int(b.width)!=u->h[3]||
       int(b.height)!=u->h[4]||int(tu.mtsIdx[COMP_Y])!=u->h[15]||int(intra)!=u->h[8]||qp.Qp(false)!=u->h[5])return false;
    for(int y=0,i=0;y<u->h[4];y++)for(int x=0;x<u->h[3];x++,i++){
       int v=p.at(x,y);if(map)v=lut[std::clamp(v,0,1023)];
       if(q.at(x,y)!=u->data[7*i+3]||v!=u->data[7*i+1]||res.at(x,y)!=u->data[7*i+2])return false;
    }
    return true;
 }
};
inline Tap& tap(){static Tap t;return t;}
struct Trace {
 int first=-1,n=0,orig=-1,want=-1,sj=-1;
 int nEdges=0,losers=0,splices=0,forces=0;
 bool all=false;
 Edge inject{};
 void* start=nullptr;
 std::vector<Edge> arcs;
 std::vector<Cand> paths;
};
inline thread_local Trace* active=nullptr;
void replay(TransformUnit&,const QpParam&,Snapshot&,Trace&);
}
