#include "model25.hpp"
#include "visible12.hpp"
#include "frontend.hpp"
namespace stage2 {
unsigned current=0;
using Decoder=survivor::Path<WIDTH25,GAIN25>;
static unique_ptr<Decoder> model;
static node5::Position pending{};
static bool fresh=false;
static Event curr{};
static int run,task,last,count,pre;

static bool started=false;
static unsigned smallLen(int k){return min(7,len(k));}
void select(unsigned id){
 if(started&&current!=id)throw runtime_error("conflicting SPS");
 if(started)return;
 if(id!=CODE25)throw runtime_error("nonmatching D6-25 model");
 model=make_unique<Decoder>();model->load25("path25/work/" VALUE25,".",BASE25,P8_CHECK,Q4_CHECK);
 current=id;started=true;
}
void supply(const node5::Position&q){
 pending.x=q.x;pending.y=q.y;pending.w=q.w;pending.h=q.h;pending.channel=q.channel;
 fresh=true;if(model)model->enter(q);
}
void reset(){
 if(!started)throw runtime_error("missing D6-25 SPS");
 fresh=false;model->reset();curr={};task=last=37;run=count=pre=0;
 origin6::layer=origin6::address=origin6::part=origin6::rice=origin6::ri=0;
 offset=0;width=1;sign12={};
}
inline int next(Side&s){
 curr.earlier=task;
 s.layer=origin6::layer;s.line=origin6::address;
 if(fresh){model->edge.begin<0>(pending,model->map);fresh=false;}
 return model->query(curr,s);
}
int regular(unsigned c,unsigned u,unsigned r,unsigned role,const st2::Snapshot&b,unsigned kind,unsigned mass,unsigned occ){
 auto&t=curr;auto&x=t.extra;auto&a=b.path;auto&f=b.fr;auto&s=b.sp;
 t.c=c;t.u=u;
 model->amount=r>=4096?int(r&65535u)-32768:0;
 model->secondary=r>=4096?int(r>>16)-32768:0;
 t.role=role;t.phase=a[0];t.plane=a[3];t.lw=a[4];t.lh=a[5];t.depth=a[6];t.mode=a[13];t.skip=a[14];t.merge=a[15];
 if(t.role!=last)run=0;
 x.quality=32*min(1,int(a[1]))+clamp((int(a[19])-64)/2,0,31);
 x.recency=8*smallLen(run)+smallLen(min(255,count));
 Side data{};
 if(which(t)>=0){
  memcpy(data.val,origin6::pos,20);
  data.val[12]=kind;data.val[14]=mass;data.val[15]=occ;
 }else{
 int n=a[4]+a[5];auto rel=[&](int k){return !s[k]?0:clamp(4+n-s[k]-s[k+1],1,7);};
 x.sp=8*rel(0)+rel(2);x.fr=pack(f[10],f[11]);x.shape=pack(a[7],a[8]);
 x.occupied=pack((s[18]+s[19])/2,s[22]);x.route=pack(a[2]*4+a[3],a[18]);x.legal=min(63,int(a[11]));
 }
 return next(data);
}
int resume25(unsigned c,unsigned u,unsigned role,unsigned k,unsigned mass,unsigned occ){
 auto&t=curr;t.c=c;t.u=u;t.role=role;
 if(role!=unsigned(last))run=0;
 t.extra.recency=8*smallLen(run)+smallLen(min(255,count));
 Side s{};s.val[12]=k;
 if constexpr(WIDTH25>=32){
  if(k==2){
   memcpy(s.val,origin6::pos,20);s.val[12]=k;s.val[14]=mass;s.val[15]=occ;s.layer=origin6::layer;
  }
 }
 if(fresh)throw runtime_error("D6-25 new block in suffix");
 return model->suffix(curr,s);
}
int bypass(){
 if(origin6::address==4160||origin6::address==4648){
  sign12.feed(*model);
 }
 curr.run=min(255,run);curr.already=min(255,count);curr.prefix=pre&255;
 curr.c=1362;curr.role=37;curr.r=curr.u=256;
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
 last=task=curr.role;run++;count=pre=0;origin6::address=0;
}
}
