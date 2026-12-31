#pragma once
#include "sequence.hpp"
// All positions here refer to the already observed bin sequence. The base set ignores EP packet boundaries.
struct Prefix{
 int task=37,ctx=1362,prev=37,prevCtx=1362,q=256,u=256,y=0,word=0,plane=0,phase=0,move=0,size=0;
 int count=0,pre=0,ep8=0,leading=0,run=0,ones=0,group=0,gone=0,same=0;
 int prevN=0,prevWord=0;
 void inc(const Regular&r){
  auto&v=r.event;prev=task;prevCtx=ctx;ctx=v.t&2047;task=v.task;u=v.r;q=r.row;
  if(task!=prev){run=0;ones=0;}run++;y=v.t>>11;ones+=y;
  word=((word<<1)|y)&255;plane=min(3,int(v.plane));phase=min(15,int(v.phase));move=r.move;
  if(count>0){prevN=count;prevWord=pre;}
  count=0;pre=0;leading=0;size=min(7,int(v.lw+v.lh)/2);
  if(task==prev)same++;else same=0;
  if(task==31||task>=13&&task<=16){group++;gone+=y;}else group=gone=0;
 }
 void bit(int v){if(count==leading)leading+=v;pre=((pre<<1)|v)&65535;ep8=((ep8<<1)|v)&255;count++;}
};
constexpr int EPW=23;
const char* unit[EPW]={"base","role","role_last","site","site_status","context","prefix","prior_runs","confidence","area","order","short_prefix","paired_role","path","address","adjacent","length","length_role","length_status","length_last","length_ctx","length_prefix","length_geometry"};
inline void feats(int *x,const Prefix&p,int n,int j){
 int r=p.task,a=min(15,p.count),b=min(7,p.count),ctx=p.ctx,z=p.y,s=min(3,p.run),f=min(3,p.ones),slot=p.plane;
 int phase=p.phase,v=p.pre;
 x[0]=0;x[1]=r;x[2]=r*2+z;
 x[3]=r*16+a;x[4]=x[3]*2+z;
 x[5]=ctx*8+b;x[6]=x[4]*8+(v&7);
 x[7]=x[4]*4+min(3,p.prevN);x[8]=x[4]*4+(p.q>>7);x[9]=x[4]*4+(p.size>>1);
 x[10]=x[3]*16+4*s+f;x[11]=x[4]*16+(p.word&15);
 x[12]=r*152+(p.prev*4+min(3,b));x[13]=(16*phase+a)*8+slot*2+z;x[14]=x[5]*2+z;
 x[15]=r*512+min(7,p.count)*64+(p.ep8&63);
 int len=min(n,6),pos=min(j,3);
 x[16]=len*4+pos;
 x[17]=r*28+x[16];x[18]=x[17]*2+z;
 x[19]=x[18]*8+b;x[20]=(ctx*4+min(3,n))*4+min(3,j);
 x[21]=x[18]*16+(v&15);
 x[22]=x[17]*8+p.size;
}
constexpr int numval[EPW]={1,38,76,608,1216,10904,9728,4864,4864,4864,9728,19456,5776,2048,21808,19456,28,1064,2128,17024,21808,34048,8512};
struct Hist{int a=0,b=0;};
inline int ep_row(int a,int b,double k){return clamp(int((b+.5*k)*512/(k+a+b)),0,511);}

