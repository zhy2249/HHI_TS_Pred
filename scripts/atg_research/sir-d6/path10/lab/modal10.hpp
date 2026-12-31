#pragma once
#include "vectors10.hpp"
namespace mode10{
constexpr int nf=64, nt=49;
static const char*id10[nf]={
 "zero","raw","shift","final","d1","d2","merge","disagree",
 "id","id2","prev","prev2","prevY","prevD","prevF","prevG",
 "age","since","n","flow","trend","signal","cabac","support",
 "u0","u1","u2","u3","u4","u5","u6","u7","u8","u9","u10","u11",
 "lastY","prevTag","plane","earlier","pLoc","depth","width","place","xys","slope","qHint","order",
 "syntax","pred","idx","shape","flags","cuTra","cuMotion","cbf","tform","endY","endC","scale","qp","history","pre","group"
};
inline int quant10(float p){return clamp(int(lrintf(p*3))+16,0,31);}
inline int split10(int row){return row==512?8:row>>5;}
struct Row10{
 U f[nf],source,bit,tag,seq;uint16_t u,r,q,ctx;
};
static_assert(sizeof(Row10)==76);
struct Gather{
 int cnt[1424]{},last[1424]{},age[1424]{},y0[1424]{},prev[4]{},old=0,delta=0,score=0,ch=0,loc=0,active=0,pos=0,depth0=0;
 void prepare(const Event&e,const Side&z,const Snap&u,int q,int tag,Row10&r){
  int i=e.role==37?1363+ep_site(z.line):e.c;
  int b=e.role==37?512:e.u,m=e.role==37?512:e.r;
  int d=quant10(prior[m]-prior[b]),v=quant10(prior[q]-prior[m]);
  r.u=b;r.q=q;r.r=m;r.ctx=i;r.tag=tag;
  auto*t=r.f;
  *t++=0;*t++=split10(b);*t++=split10(m);*t++=split10(q);
  *t++=d;*t++=v;*t++=pack(clamp(d-12,0,7),clamp(v-12,0,7));
  *t++=4*(q<b)+2*(q<m)+(m<b);
  *t++=i&63;*t++=i>>6;
  *t++=prev[0];*t++=prev[1];*t++=old&15;*t++=delta;*t++=score;*t++=ch;
  *t++=min(31,len(active));*t++=cnt[i]?min(31,len(active-age[i])):0;
  *t++=min(31,len(cnt[i]));*t++=cnt[i]?quant10(prior[q]-prior[last[i]]):0;
  *t++=cnt[i]?split10(last[i]):16;*t++=cnt[i]?y0[i]:2;
  *t++=e.role==37?0:e.phase==8?pack(z.val[7],z.val[12]):pack(z.val[12]/32,z.val[13]/32);
  *t++=e.role==37?min(63,int(z.val[0])):e.phase==8?pack(z.val[15],logbin(z.val[14])):min(63,int(z.val[16]));
  Atom a{};a.set(e,z);assert(!a.pass());
  for(int j=0;j<12;j++)*t++=a.key[j];
  *t++=old&1;*t++=(prev[0]&31)+32*(old&1);*t++=e.plane&7;*t++=e.earlier&63;
  *t++=e.extra.loc&63;*t++=e.depth&63;*t++=pack(e.lw,e.lh);*t++=min(63,len(pos));
  *t++=which(e)<0?e.extra.legal&63:pack(logbin(z.val[2]),logbin(z.val[3]));
  *t++=which(e)<0?e.extra.route&63:pack(quant(z.val[2],z.val[2]+z.val[3]+1),quant(z.val[4],z.val[4]+z.val[5]+1));
  *t++=e.extra.quality&63;*t++=e.phase&63;
  *t++=u.step;*t++=u.pred;*t++=min(31,int(u.idx));*t++=pack(u.aff,u.sub);
  *t++=u.aux%4+4*!!u.detail+8*!!u.extra;*t++=u.joint+8*!!u.sbt;*t++=pack(len(u.dh),len(u.dv));*t++=u.mask;
  *t++=min(15,int(u.nst[u.plane?u.plane-1:0]))+16*!!u.skip;
  *t++=len(u.end[0]);*t++=pack(logbin(u.end[1]),logbin(u.end[2]));
  *t++=min(31,int(u.chroma));*t++=min(31,int(u.qp)/3);
  *t++=e.history&63;*t++=e.prefix&63;*t++=min(63,int(z.layer));
  assert(t-r.f==nf);
 }
 void commit(const Row10&r,int y){
  int i=r.ctx;age[i]=active++;cnt[i]++;y0[i]=y;last[i]=r.q;prev[1]=prev[0];prev[0]=r.tag;
  old=((old<<1)|y)&31;score=split10(r.q);delta=r.f[5];ch=i&63;
 }
};
template<class Fct>void pick10(const Meta&m,int slot,int clip,Fct fun){
 Input x(m);Extra s(m);auto modes=readSnap(snapfile(m.id));
 auto cost=get7<Price10>("path10/work/"+to_string(m.id)+".q",x.n);
 size_t j=0;Snap u{};Gather g{};int frame=0;
 for(size_t k=0;k<x.n;k++){
  auto e=x[k];auto&b=s[k];int y=e.y;e.y=0;
  if(j<modes.size()&&modes[j].at==k)u=modes[j++];
  if(b.flag&32){g=Gather{};frame++;}
  if(b.flag&2)g.pos=0;
  int tag=task7(e,b);if(tag==37||tag==38)continue;
  Row10 row{};g.prepare(e,b,u,cost[k].q[slot],tag,row);
  g.commit(row,y);g.pos++;
  row.source=m.id;row.bit=y;row.seq=m.seq;
  if(clip<=0||uint64_t(uint32_t(2654435761u*uint32_t(k+9001*m.id))) * x.n < (uint64_t(clip)<<32))fun(row);
 }
 assert(j==modes.size()&&frame==m.frames);
}
}

