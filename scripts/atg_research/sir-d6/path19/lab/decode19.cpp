#include "run18.hpp"
#include "visible12.hpp"
#include "frontend.hpp"
#include "packet19.h"
namespace stage2 {
unsigned current=0;
using Decoder=direct18::MODEL18;
static unique_ptr<Decoder> model;
static node5::Position pending{};
static bool fresh=false;
static Event curr{},previous{};
static int run,task,last,count,pre;

static bool started=false;
static unsigned smallLen(int k){return min(7,len(k));}
void select(unsigned id){
 if(started&&current!=id)throw runtime_error("conflicting SPS");
 if(started)return;
 if(id!=CODE18)throw runtime_error("nonmatching D6-18 model");
 model=make_unique<Decoder>();model->prepare(".",BASE18,P8_CHECK,Q4_CHECK,GATE18);
 current=id;started=true;
}
void supply(const node5::Position&q){
 pending.x=q.x;pending.y=q.y;pending.w=q.w;pending.h=q.h;pending.channel=q.channel;
 fresh=true;if(model)model->enter(q);
}
void reset(){
 if(!started)throw runtime_error("missing D6-18 SPS");
 fresh=false;model->reset();curr={};previous={};task=last=37;run=count=pre=0;
 origin6::layer=origin6::address=origin6::part=origin6::rice=origin6::ri=0;
 offset=0;width=1;sign12={};
}
inline int next(Side&s){
 curr.run=min(255,run);curr.earlier=task;curr.already=min(255,count);curr.prefix=pre&255;
 s.layer=origin6::layer;s.line=origin6::address;
 if(fresh){model->edge.begin<0>(pending,model->map);fresh=false;}
 return model->query(curr,s);
}
int regular19(unsigned key,unsigned r,Packet19 p){
 auto&t=curr;auto&x=t.extra;
 t.c=key&2047;t.u=key>>17;t.role=(key>>11)&63;
 model->amount=r>=4096?int(r)-32768:0;
 t.r=e10::oddsRow(t.u,(model->amount+194)>>2);
 t.phase=p.phase;t.plane=p.plane;t.lw=p.lw;t.lh=p.lh;t.depth=p.depth;t.mode=p.mode;t.skip=p.skip;t.merge=p.merge;
 if(t.role!=last)run=0;
 x.quality=p.quality;x.recency=8*smallLen(run)+smallLen(min(255,count));
 Side data{};
 if(which(t)>=0){
  memcpy(data.val,origin6::pos,20);
  data.val[12]=p.kind;data.val[14]=p.sp;data.val[15]=p.fr;
 }else{
  x.sp=p.sp;x.fr=p.fr;x.shape=p.shape;
  x.occupied=p.occupied;x.route=p.route;x.legal=p.legal;
 }
 return next(data);
}
int bypass(){
 if(origin6::address==4160||origin6::address==4648){
  sign12.feed(*model);
 }
 curr=previous;curr.c=1362;curr.role=37;curr.r=curr.u=256;
 Side data{};data.val[0]=width;data.val[1]=offset;data.val[2]=origin6::part;data.val[3]=origin6::rice;data.val[4]=origin6::ri;
 return next(data);
}
void commit(unsigned y){
 model->commit(y);
 if(curr.role==37){
  pre=((pre<<1)|y)&255;count++;
  if(++offset>=width){width=1;offset=0;if(origin6::part!=1)origin6::address=0;}
  return;
 }
 previous=curr;last=task=curr.role;run++;count=pre=0;origin6::address=0;
}
}
