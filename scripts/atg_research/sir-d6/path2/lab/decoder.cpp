#include "contrast.hpp"
#include "frontend.hpp"
namespace stage2 {
unsigned current=0;
static unique_ptr<Transfer<true>> m4;
static unique_ptr<Transfer<false>> m8;
static __m256i feedback;
static State state;
static Event curr{},previous{};
static Atom word{};
static int run,task,last,count,pre;
static bool light;
static bool started=false;
static unsigned smallLen(int k){return min(7,len(k));}
template<bool B>void openModel(Transfer<B>&v,Plan spec,uint64_t check){
 v.restore(spec);
 const auto*data=reinterpret_cast<const U*>(&v.weights);
 uint64_t test=0;
 for(size_t i=0;i<sizeof(v.weights);i++)test=test*65599+data[i];
 if(test!=check)throw runtime_error("weight ID mismatch");
}
void select(unsigned id){
 if(started&&current!=id)throw runtime_error("conflicting SPS");
 if(started)return;
 if(id==0xd638){
  m8=make_unique<Transfer<false>>();openModel(*m8,{"Flux","",4,0,1.f},F8_CHECK);light=false;
 }else if(id==0xd634){
  m4=make_unique<Transfer<true>>();openModel(*m4,{"Mix","",3,0,1.f},M4_CHECK);light=true;
 }else throw runtime_error("not a D6-02 stream");
 current=id;started=true;
}
void reset(){
 if(!started)throw runtime_error("missing D6-02 SPS");
 state.reset();curr={};previous={};task=last=37;run=count=pre=0;
 origin6::layer=origin6::address=origin6::part=origin6::rice=origin6::ri=0;
 offset=0;width=1;
}
inline int next(Side&s){
 curr.run=min(255,run);curr.earlier=task;curr.already=min(255,count);curr.prefix=pre&255;
 s.layer=origin6::layer;s.line=origin6::address;
 word.set(curr,s);feedback=_mm256_setzero_si256();
 return light?m4->query(state,word,feedback):m8->query(state,word,feedback);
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
 curr=previous;curr.c=1362;curr.role=37;curr.r=curr.u=256;
 Side data{};data.val[0]=width;data.val[1]=offset;data.val[2]=origin6::part;data.val[3]=origin6::rice;data.val[4]=origin6::ri;
 return next(data);
}
void commit(unsigned y){
 if(light)m4->commit(state,word,feedback,y);
 else m8->commit(state,word,feedback,y);
 if(curr.role==37){
  pre=((pre<<1)|y)&255;count++;
  if(++offset>=width){width=1;offset=0;if(origin6::part!=1)origin6::address=0;}
  return;
 }
 previous=curr;last=task=curr.role;run++;count=pre=0;origin6::address=0;
}
}
