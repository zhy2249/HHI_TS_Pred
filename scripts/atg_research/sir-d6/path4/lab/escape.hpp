#pragma once
#include "base4.hpp"
namespace rz {
struct Path{
 int state=0,mode=1,prev=0,prev2=0,depth=0,high=0,edge=0,phase=0;
 unsigned offset=0,num=0;int tail=0;
 void reset(){*this=Path{};}
 static inline bool rice(const Event&e,const Side&s){return e.role==37&&s.line==4621;}
 void enter(const Side&s){
  if(s.flag&40){int id=mode;reset();mode=id;}
  if(s.flag&16){depth=0;high=0;edge=0;}
 }
 void step(int mag){
  static constexpr uint64_t transitions[3]={0,587280912ULL,6274468666787591456ULL};
  state=int((transitions[mode]>>(state*8+(mag&1)*4))&15);
  prev2=prev;prev=min(63,mag);depth++;high+=mag>1;edge+=mag!=0;
 }
 int pivot(int k)const{return (1+(state&1))<<k;}
 void close(int k){
  int rem=offset+num,z=pivot(k);
  step(rem==z?0:rem<z?rem+1:rem);tail=0;phase=0;
 }
 void post(const Event&e,const Side&s){
  int j=phase4(e,s);int y=e.y;
  if(j>=0){if(!y)step(j);return;}
  if(e.role==37&&s.line==4589){step(8+y);return;}
  if(!rice(e,s))return;
  auto*t=s.val;int pre=t[4],k=t[3];
  if(t[2]==1){
   if(!pre)num=offset=0;
   if(!y){
    offset=pre<5?pre<<k:((1u<<(pre-5))+4u)<<k;
    tail=k+max(0,pre-5);phase=1;
    if(!tail)close(k);
   }
  }else{
   assert(t[2]==2);
   if(!t[1]){
    offset=pre<5?pre<<k:((1u<<(pre-5))+4u)<<k;
    tail=t[0];phase=1;
   }
   num=2*num+y;
   assert(phase&&tail>0);
   if(!--tail)close(k);
  }
 }
};
struct Input4{
 U group,k,code,pos,len,st,recent,earlier,fill,history,nz,part,run,plane,quality,depth,bin;
 uint16_t row;
};
inline Input4 sample(const Path&t,const Event&e,const Side&s,int q){
 auto*x=s.val;int pc=x[4],n=x[0],u=x[1],k=x[3],pref=x[2]==1;
 int pivot=1+(t.state&1);int g=pref?min(6,pc):7+min(4,u);
 int small=(pc==pivot&&(t.num==0));
 int slot=pref?min(3,pc-pivot+2):(pc<pivot?0:pc>pivot?1:small?2:3);
 assert(t.depth<=16&&t.edge<=16&&k<=31);
 return {U(g),U(k),U(pc),U(u),U(n),U(t.state),U(t.prev),U(t.prev2),U(t.high),U(slot),U(t.edge),U(x[2]),U(t.num&7),e.plane,e.extra.quality,U(t.depth),e.y,uint16_t(q)};
}
inline string file(const Meta&m){return "path4/work/rice_"+to_string(m.id)+".bin";}
}

