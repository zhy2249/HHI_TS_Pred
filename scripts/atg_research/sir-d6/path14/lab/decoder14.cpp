#include "shape14.hpp"
#include "visible12.hpp"
#include "frontend.hpp"
namespace stage2 {
unsigned current=0;
using Large=prism13::Strong;
using Light=prism13::Engine<false,24576+(X14<<16)>;
static unique_ptr<Large> m8;
static unique_ptr<Light> m4;
static node5::Position pending{};
static bool fresh=false;
static Event curr{},previous{};
static int run,task,last,count,pre;

static bool started=false;
static unsigned smallLen(int k){return min(7,len(k));}
void select(unsigned id){
 if(started&&current!=id)throw runtime_error("conflicting SPS");
 if(started)return;
 if(id!=0xd68d&&id!=0xd65d)throw runtime_error("not a D6-13 stream");
 if(id==0xd68d){m8=make_unique<Large>();m8->prepare(".",Y8_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK,H13_CHECK);}
 else{m4=make_unique<Light>();m4->prepare(".",X14_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK,L13_CHECK);}
 current=id;started=true;
}
void supply(const node5::Position&q){
 pending.x=q.x;pending.y=q.y;pending.w=q.w;pending.h=q.h;pending.channel=q.channel;
 fresh=true;if(m8)m8->enter(q);else m4->enter(q);
}
void reset(){
 if(!started)throw runtime_error("missing D6-13 SPS");
 fresh=false;if(m8)m8->reset();else m4->reset();curr={};previous={};task=last=37;run=count=pre=0;
 origin6::layer=origin6::address=origin6::part=origin6::rice=origin6::ri=0;
 offset=0;width=1;sign12={};
}
inline int next(Side&s){
 curr.run=min(255,run);curr.earlier=task;curr.already=min(255,count);curr.prefix=pre&255;
 s.layer=origin6::layer;s.line=origin6::address;
 if(m8){if(fresh){m8->edge.begin<0>(pending,m8->map);fresh=false;}return m8->query(curr,s);}
 if(fresh){m4->edge.begin<0>(pending,m4->map);fresh=false;}
 return m4->query(curr,s);
}
int regular(unsigned c,unsigned u,unsigned r,unsigned role,const st2::Snapshot&b,unsigned kind,unsigned mass,unsigned occ){
 auto&t=curr;auto&x=t.extra;auto&a=b.path;auto&f=b.fr;auto&s=b.sp;
 t.c=c;t.u=u;t.r=r;t.role=role;t.phase=a[0];t.plane=a[3];t.lw=a[4];t.lh=a[5];t.depth=a[6];t.mode=a[13];t.skip=a[14];t.merge=a[15];
 if(t.role!=last)run=0;
 int n=a[4]+a[5];auto rel=[&](int k){return !s[k]?0:clamp(4+n-s[k]-s[k+1],1,7);};
 x.quality=32*min(1,int(a[1]))+clamp((int(a[19])-64)/2,0,31);
 x.recency=8*smallLen(run)+smallLen(min(255,count));
 x.sp=8*rel(0)+rel(2);x.fr=pack(f[10],f[11]);x.shape=pack(a[7],a[8]);
 x.occupied=pack((s[18]+s[19])/2,s[22]);x.route=pack(a[2]*4+a[3],a[18]);x.legal=min(63,int(a[11]));
 Side data{};
 if(which(t)>=0){
  memcpy(data.val,origin6::pos,20);
  data.val[12]=kind;data.val[14]=mass;data.val[15]=occ;
 }
 return next(data);
}
int bypass(){
 if(origin6::address==4160||origin6::address==4648){
  if(m8)sign12.feed(*m8);else sign12.feed(*m4);
 }
 curr=previous;curr.c=1362;curr.role=37;curr.r=curr.u=256;
 Side data{};data.val[0]=width;data.val[1]=offset;data.val[2]=origin6::part;data.val[3]=origin6::rice;data.val[4]=origin6::ri;
 return next(data);
}
void commit(unsigned y){
 if(m8)m8->commit(y);else m4->commit(y);
 if(curr.role==37){
  pre=((pre<<1)|y)&255;count++;
  if(++offset>=width){width=1;offset=0;if(origin6::part!=1)origin6::address=0;}
  return;
 }
 previous=curr;last=task=curr.role;run++;count=pre=0;origin6::address=0;
}
}
