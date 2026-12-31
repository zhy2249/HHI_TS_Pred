#pragma once
#include "E11Mode.h"
#include "UnitTools.h"
#include <algorithm>
#include <array>
#include <cstdlib>
namespace E11 {
struct Change{
  int at;
  TCoeff before,after;
};
struct Option{
  int64_t margin;
  int used;
  TCoeff diff;
  Change edits[24];
  void apply(TCoeff* q,bool take)const{
     for(int i=0;i<used;i++)q[edits[i].at]=take?edits[i].after:edits[i].before;
  }
};
struct Frontier{
  bool active=false;
  bool shadow=false;
  int count=0;
  Option pool[4];
};
inline Frontier& frontier(){static thread_local Frontier f;return f;}
// A runner-up joins the ordinary winning path at a node carrying the same DQ state.
// Preserve the number of scan positions. Keep the four smallest surrogate gaps.
template<class Dec> void retain(const TransformUnit&tu,CompID c,const TCoeff*x,
                       const ScanElement*scan,const Dec*paths,int best,int last,const TCoeff*q){
  auto &f=frontier();
  if(!f.active||best<0||last<=0||tu.cs->slice->m_depQuantEnabledIdc!=1||c!=COMP_Y)return;
  int64_t limit=4ll<<15;
  int worst=0;
  auto visit=[&](int initial,int pos,int64_t gap,bool runner){
     if(gap<0||gap>=limit)return;
     int op=initial,base=initial;
     Option opt;opt.used=0;opt.diff=0;opt.margin=gap;
     for(int i=pos;i<=last;i++){
        if(op<0||op>=8)return;
        const auto &node=paths[i*8+op];
        const bool divergence=i==pos&&runner;
        int u=divergence?node.otherLevel:node.absLevel;
        if(u<0)return;
        op=divergence?node.otherId:node.prevId;
        const int r=scan[i].idx;
        TCoeff y=x[r]<0?-u:u;
        if(y!=q[r]){
           if(opt.used>=24)return;
           opt.edits[opt.used++]={r,q[r],y};opt.diff+=u-std::abs(q[r]);
        }
        if(i==last){
           if(op!=-1||u==0)return;
        }else if(op<0)return;
        if(runner){
           if(base<0||base>=8)return;
           base=paths[i*8+base].prevId;
           if(op==base)break;
        }
     }
     if(!opt.used)return;
     auto &slot=f.pool[f.count<4?f.count++:worst];
     slot.diff=opt.diff;slot.used=opt.used;slot.margin=gap;
     std::copy_n(opt.edits,opt.used,slot.edits);
     if(f.count==4){
        worst=0;for(int j=1;j<4;j++)if(f.pool[j].margin>f.pool[worst].margin)worst=j;
        limit=f.pool[worst].margin;
     }
  };
  for(int j=0;j<4;j++)if(j!=best)visit(j,0,paths[j].rdCost-paths[best].rdCost,false);
  int a=best;
  for(int i=0;i<=last&&a>=0;++i){
     const auto&u=paths[8*i+a];
     if(a<4&&u.otherId!=-2)visit(a,i,u.otherCost-u.rdCost,true);
     a=u.prevId;
  }
}
}
