#pragma once
#include "samples.hpp"
using U=unsigned char;
constexpr int NT=37,NF=336;
constexpr double eta=0.69314718055994530942/16.;
int dir0[NT];
struct Segment{string id;int i,title,ra,n,bits;};
vector<Segment> segments;
void setup(){
 init();
 ifstream f("meta/panel.txt"),r("meta/role.txt");for(int&a:dir0)r>>a;assert(r);
 Segment s;
 while(f>>s.id>>s.i>>s.title>>s.ra>>s.n>>s.bits)segments.push_back(s);
 assert(segments.size()==64);
}
int red(int d){return d<=-25?0:d<=-6?1:d<6?2:d<25?3:4;}
int turn(int x){return x<-40?0:x<-12?1:x<-3?2:x<0?3:x<4?4:x<13?5:x<41?6:7;}
struct Emit{
 int role=37,node=1362,y=0,q=256,r=256,when=-10000;
 int err()const{return y?511-q:q;}
 int surprise()const{return err()>>6;}
 int sign()const{return (y<<2)+(err()>>7);}
 int move()const{return red(q-r);}
};
struct Bus{
 Emit h[4],local[9][2],foreign[9];int tick=0,p=0,run=0,run1=0;
 int trend[9]{},tally[9]{},prevY[9]{},score=0,pop=0;
 int history=0;
 Emit slots[NT],recent[4];
 int ticks[NT]{},lastgap[9]{},rs[9]{},ones[9]{},support[9]{},window[NT]{},used[NT]{};
 int level=0,same=0,prev=0,rate=0,number=0,age=0;
 int lastRole=-1; int hi[4]{};
 
 int buckettime(int k){return k<=2?0:k<=8?1:k<=32?2:3;} void end(const Record&v){
  int m=v.task,j=dir0[m],y=v.t>>11;
  Emit r{m,v.t&2047,y,v.b,v.r,tick};
  int e=(y*1024-2*v.b-1);
  if(lastRole!=m){
   if(lastRole>=0){
    for(int i=3;i>0;i--)recent[i]=recent[i-1],hi[i]=hi[i-1];
    recent[0]=h[0];hi[0]=(min(run,7)<<2)+min(3,run1);
   }
   lastRole=m;
  }
  if(h[0].role==37||dir0[h[0].role]!=j){lastgap[j]=buckettime(tick-local[j][0].when);rs[j]=0;ones[j]=0;}
  rs[j]=min(31,rs[j]+1);ones[j]=min(31,ones[j]+y);
  slots[m]=r;window[m]=((window[m]<<1)|y)&7;used[m]=clamp(used[m]*3/4+e,-4095,4095);
  ticks[m]=min(ticks[m]+1,1023);
  int w=y?(r.q-r.r):(r.r-r.q);
  support[j]=clamp(support[j]*3/4+w,-2047,2047);
  rate=clamp(rate*7/8+w,-2047,2047);
  if(h[0].role!=m){run=0;run1=0;}
  run=min(15,run+1);run1=min(15,run1+y);
  for(int k=3;k>0;k--)h[k]=h[k-1];h[0]=r;
  local[j][1]=local[j][0];local[j][0]=r;
  for(int k=0;k<9;k++)if(k!=j)foreign[k]=r;
  history=((history<<1)|y)&255;
  trend[j]=clamp(trend[j]*3/4+e,-4095,4095);
  score=clamp(score*7/8+e,-8191,8191);
  tally[j]=min(tally[j]+1,2047);prevY[j]=((prevY[j]<<1)|y)&15;
  pop=((pop<<1)|(r.err()>=256))&63;
  tick++;
 }
};
struct Feature{string key;int kind;int owner;};
vector<Feature> field;
inline int bucket(int x){return x<=1?0:x<=3?1:x<=15?2:3;}
inline int clamp8(int v){return clamp(v,0,7);}
template<bool catalog=false>
inline int build(const Record&v,const Bus&b,U*dst){
 int at=0;
 auto add=[&](int k,const char*name,int mode,int source=-1){
   assert(0<=k&&k<256&&at<NF);dst[at++]=U(k);
   if constexpr(catalog)field.push_back({string(name)+(source<0?"":"_"+to_string(source+1)),mode,source});
 };
 int a=v.task,g=dir0[a],c=v.t&2047,r=v.r,q=v.b;
 int u=r>>6,z=q>>6,s=turn(q-r),ct=c&15,f=c&31;
 // 0 current only, 1 filtered own history, 2 shared only among identical filter families if source==g
 add(0,"bias",0);add(c&255,"ctx",0);add(q>>2,"qbin",0);
 add(u*8+z,"raw_q",0);add(u*8+s,"raw_signed",0);
 add((r>>5)*8+s,"row_shift",0);add(f*8+z,"ctx_q",0);add(f*8+s,"ctx_bias",0);
 add(ct*16+(u>>1)*4+(s>>1),"confidence",0);
 add(((c&63)<<2)+(q>>7),"ctx_pos",0);
 add((r>>4)*8+z,"prob",0);
 auto&x=b.local[g][0];auto&y=b.local[g][1];int pc=x.node&31;
 add(pc*8+x.sign(),"own_last",1);add((x.node&127)*2+x.y,"own_token",1);
 add(8*ct+x.sign(),"own_ctx_err",1);add((y.node&127)*2+y.y,"own_second",1);
 add(b.prevY[g]*8+z,"own_run",1);add(ct*16+b.prevY[g],"own_ctx_run",1);
 add(clamp8((b.trend[g]+2048)>>9)*8+z,"own_trend",1);
 add(64*(x.node==c)+x.sign()*8+z,"own_echo",1);
 add(x.role*4+x.y*2+y.y,"own_route",1);
 add((f<<3)+4*(x.node==c)+2*x.y+y.y,"own_match",1);
 add((r>>7)*32+4*clamp8((b.trend[g]+1024)>>8)+(s>>1),"own_belief",1);
 // 3 syntax known, 4 actual public bit, 5 prediction and realized error.
 for(int j=0;j<4;j++){
  auto&h=b.h[j];int k=h.node;
  add(k&255,"context",3,j);
  add(h.role*4+(q>>7),"reader",3,j);
  add((k&127)*2+h.y,"token",4,j);
  add((k&63)*4+2*h.y+(r>>8),"condition",4,j);
  add(8*ct+h.sign(),"ctx_err",5,j);
  add(8*(k&31)+h.sign(),"status",5,j);
  add(32*(h.q>>6)+16*h.y+s*2+(q>>8),"transfer",5,j);
  add((h.role%32)*8+h.sign(),"err",5,j);
 }
 auto &h=b.h[0];auto &t=b.h[1];auto&k=b.foreign[g];
 add((h.node-c+2048)&255,"relative",3);
 add(((h.node&15)<<4)+ct,"ctx_pair",3);
 add(((t.node&15)<<4)+(h.node&15),"route_pair",3);
 add(((h.node&7)<<5)+(ct<<1)+h.y,"pair_token",4);
 add(16*ct+(b.history&15),"ctx_history",4);
 add((q>>5)*16+(b.history&15),"q_history",4);
 add((s<<4)+(b.history&15),"d_history",4);
 add((h.role%32)*8+(b.history&7),"src_history",4);
 add((t.node&63)*4+(b.history&3),"prev_history",4);
 add(min(b.run,7)*8+min(b.run1,7),"live_count",4);
 add(64*(q>>7)+8*min(b.run,7)+min(b.run1,7),"q_count",4);
 add(b.history,"raw_history",4);
 add(min(b.run,7)*32+(f&7)*4+(b.history&3),"chain",4);
 add(8*h.sign()+t.sign(),"err_pair",5);
 add((b.pop<<2)+(s>>1),"confidence_run",5);
 add((clamp8((b.score+2048)>>9)<<5)+z*4+(s>>1),"trend",5);
 add((clamp8((b.score+2048)>>9)<<4)+ct,"ctx_trend",5);
 add((k.node&127)*2+k.y,"other_token",6);
 add((k.role%32)*8+k.sign(),"other_err",6);
 add((f<<3)+k.sign(),"other_ctx",6);
 add((k.role%32)*8+4*k.y+bucket(b.tick-k.when),"other_age",6);
 add(h.role*4+(s>>1),"route_weight",3);
 // Every public source has an identical, finite schedule.
 for(int j=0;j<9;j++){
  auto&v0=b.local[j][0];int age=bucket(b.tick-v0.when);int a0=v0.when<0?0:1+age;
  add(4*(v0.node%64)+age,"source_path",7,j);
  add(v0.when<0?0:1+((v0.node%31)<<3)+4*v0.y+age,"source_token",8,j);
  add((a0*8+v0.sign())*4+(q>>7),"source_error",9,j);
  add((a0*8+clamp8((b.trend[j]+1024)>>8))*4+(s>>1),"source_drive",9,j);
  add((a0*5+v0.move())*8+v0.sign(),"source_state",9,j);
 }

 // A fresh source register is written once when that task is completed. No read of the present truth.
 int motion=std::min(3,int(v.skip)),mode=std::min(3,int(v.mode)),plane=std::min(3,int(v.plane));
 int aspect=(v.lw<v.lh?0:(v.lw==v.lh?1:2)),extent=clamp(int(v.lw+v.lh),0,15);
 int shape=std::min(3,int(v.depth))*4+aspect;
 add(64*mode+16*motion+4*plane+(z>>1),"mode_plane",10);
 add(16*extent+shape,"area",10);
 add(32*(extent>>1)+4*z+mode,"shape_conf",10);
 add(16*(v.phase&15)+4*motion+mode,"stage",10);
 add(16*ct+4*motion+mode,"ctx_shape",10);
 add((v.phase&15)*16+2*s+(r>>8),"phase_move",10);
 add((q>>4)*8+((v.lw+v.lh)&7),"bin_area",10);
 add(8*clamp8((b.rate+256)>>6)+s,"gain_trace",11);
 add(16*ct+clamp((b.rate+256)>>5,0,15),"ctx_gain",11);
 add(32*clamp8((b.score+1024)>>8)+8*clamp((b.rate+256)>>7,0,3)+s,"pred_gain",11);
 add(ct*16+b.prevY[g],"same_word",12);
 add(clamp8(b.run)*32+min(b.run1,3)*8+z,"course",11);
 add(64*plane+(b.history&63),"plane_history",11);
 add(64*motion+(b.history&63),"skip_history",11);
 add((v.phase&15)*16+(b.history&15),"phase_history",11);
 add(((h.node&31)*8)+(t.node&7),"two_words",11);
 add((h.node&31)*8+(k.node&7),"two_sources",11);
 add((b.tick<2?0:1+(b.h[1].role%31)*8+h.sign()),"predictor_pair",11);
 for(int j=0;j<3;j++){
  const auto&s0=b.recent[j];
  add((s0.node&127)*2+s0.y,"last_segment",11,j);
  add((s0.role&31)*8+min(7,b.hi[j]>>2),"segment_size",11,j);
  add((s0.role&31)*8+s0.sign(),"segment_status",11,j);
 }
 for(int j=0;j<9;j++){
  auto &src=b.local[j][0];
  int t=b.tick-src.when;
  int life=src.when<0?0:t<=1?1:t<=3?2:t<=7?3:t<=15?4:t<=31?5:t<=127?6:7;
  int class0=src.when<0?0:1+(src.role%7);
  add(32*life+8*(b.prevY[j]&3)+(s>>0),"recent_weight",13,j);
  add(32*life+4*class0+(b.prevY[j]&3),"recent_kind",13,j);
  add(32*life+4*min(7,b.rs[j])+min(3,b.ones[j]),"recent_pop",13,j);
  add(32*life+4*clamp8((b.support[j]+128)>>5)+(z>>1),"recent_gain",13,j);
  add(16*ct+4*(b.prevY[j]&3)+bucket(t),"source_cross",13,j);
  add((src.node&31)*8+(b.prevY[j]&7),"source_word",13,j);
  add((b.prevY[j]&15)*16+min(3,b.rs[j])*4+plane,"source_count",13,j);
  add((b.prevY[j]&15)*16+clamp8((b.trend[j]+1024)>>8)*2+int(b.lastgap[j]>1),"source_trace",13,j);
 }
 for(int j=0;j<NT;j++){
  auto &src=b.slots[j];int t=b.tick-src.when;
  int life=src.when<0?0:t==1?1:t<=3?2:t<=7?3:t<=15?4:t<=63?5:t<=255?6:7;
  int group=src.when<0?0:1+src.node%7;
  add(life*32+(b.window[j]&3)*8+group,"actor_word",14,j);
  add(life*32+src.sign()*4+(s>>1),"actor_error",14,j);
  add(life*32+clamp8((b.used[j]+1024)>>8)*4+(z>>1),"actor_drive",14,j);
 }
 return at;
}
int define(){
 U tmp[NF];Record z{};Bus b;
 int n=build<true>(z,b,tmp);
 assert(n==int(field.size()));return n;
}
double weight0(const Segment&s){
 return clamp(1.e6/s.bits,.20,5.0);
}
template<typename Callback>void stream(const Segment&s,Callback act){
 File f("work/"+s.id+".obs");assert(f.size==s.n*sizeof(Record));Bus b;int fr=-1;
 while(!f.end()){
  Record x;memcpy(&x,f.next(sizeof x),sizeof x);
  if(x.fr!=fr){b=Bus();fr=x.fr;}
  act(x,b);b.end(x);
 }
}
