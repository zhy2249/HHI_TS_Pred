#pragma once
// Discrete, causal summaries indexed by spatial support. Never use the unparsed suffix.
#include "features.hpp"
struct Packet {uint32_t frame,tick,kind,x,y,w,h,channel;uint16_t f[112];};
static_assert(sizeof(Packet)==256);
struct Point {
 unsigned n=0,sg=0,nz=0,gt=0,big=0,sign=0,skip=0,cbf=0,area=0,wh=0,pred=0,inter=0,last=0,rank=0;
 int sx=0,gx=0;
 void update(unsigned g,unsigned v,unsigned y,const View&a){
  n++;rank+=g==10;
  if(g==11||g==12){sg++;nz+=y;sx+=int(512*y)-int(v);}
  if(g==13){gt++;big+=y;gx+=int(512*y)-int(v);}
  if(g==16)++sign;
  if(g==2)skip=y;
  if(g==9||g==8)cbf+=y;
  if(a.phase>1){area=a.lw+a.lh;wh=16+a.lw-a.lh;inter=a.inter;last=max(last,max({a.ypos,a.bpos,a.rpos})+0u);}
 }
};
struct Map {
 static constexpr int extent=512;
 vector<Point> patch[2];
 Map(){for(auto&v:patch)v.resize(extent*288);}
 void clear(){for(auto&v:patch)fill(v.begin(),v.end(),Point{});}
 Point at(unsigned ch,int x,int y)const{
   return (x<0||x>=2048||y<0||y>=1152)? Point{}:patch[ch][(y>>2)*extent+(x>>2)];
 }
 void assign(const Packet&p,const Point&u){
   if(!p.w||!u.area)return;
   verify(p.channel<=1&&p.x+p.w<=2048&&p.y+p.h<=1152,"offline geometry bound");
   for(unsigned y=p.y;y<p.y+p.h;y+=4)
    for(unsigned x=p.x;x<p.x+p.w;x+=4)patch[p.channel][(y>>2)*extent+(x>>2)]=u;
 }
};
struct Geo {
 Packet node{};
 Point cur{},prev{},left{},top{},corner{},prior{},last{};
 unsigned lastSig=0,lastY=0,lastX=0,burst=0,step=0,energy=0,remaining=0;
 int rolling[NUM]{},region[NUM]{},budget=0;
 void enter(const Packet&q,Map&now,const Map&past){
   if(q.kind==2){
      copy(q.f+96,q.f+112,node.f+96);cur.pred=node.f[96];return;
   }
   if(cur.area){now.assign(node,cur);prev=cur;}
   node=q;cur={};
   int x=q.x,y=q.y,u=x+int(q.w)/2,v=y+int(q.h)/2;
   left=now.at(q.channel,x-1,v);top=now.at(q.channel,u,y-1);corner=now.at(q.channel,x-1,y-1);
   prior=past.at(q.channel,u,v);
   step=energy=remaining=burst=lastSig=lastY=lastX=0;budget=0;
   fill_n(region,NUM,0);
 }
 void update(unsigned g,unsigned v,unsigned y,const View&a){
    cur.update(g,v,y,a);step++;
    int d=int(y*512)-int(v);
    rolling[g]+=d-rolling[g]/16;region[g]+=d;
    if(g==12||g==13){energy+=y;budget+=d-budget/12;}
    if(g==12&&y){lastSig=step;lastX=a.x;lastY=a.y;}
    if(g==13){lastSig=step;lastX=a.x;lastY=a.y;}
    if(g==12)burst=2*burst+y;
    if(g==13&&a.kind==1)remaining=2*remaining+y;
 }
};
struct More{
 uint16_t u[256]{};unsigned n=0;vector<string>*names=nullptr;
 void push(const char*name,int v){if(names)names->push_back(name);u[n++]=uint16_t(clamp(v,0,65535));}
 void make(const Geo&z,const View&a,unsigned g,unsigned r,unsigned m,const States&s){
    const auto &b=z.node;
    for(int k=0;k<112;k++){if(names)names->push_back("obs"+to_string(k));u[n++]=b.f[k];}
#define F(v) push(#v,v)
    F((b.x>>2)&31);F((b.y>>2)&31);F((b.x%128)+b.w);F((b.y%128)+b.h);
    F(b.x==0);F(b.y==0);F(!((b.x+b.w)%128));F(!((b.y+b.h)%128));
    F(Atg83::bits(b.f[8]));F(Atg83::bits(b.f[8])+32-(a.qp>>2));F(255+int(b.f[47])-int(b.f[79]));
    F(16+int(b.f[48])-int(a.qt));F(16+int(b.f[80])-int(a.qt));F(16+int(b.f[48])-int(b.f[80]));
    F(16+int(b.f[49])-int(a.bt));F(16+int(b.f[81])-int(a.bt));
    F(16+int(b.f[50])-int(a.depth));F(16+int(b.f[82])-int(a.depth));
    F(32+int(b.f[25])-int(a.qt));F(32+int(b.f[26])-int(a.qt));
    int id=0;
    for(const auto&v:{z.left,z.top,z.corner,z.prior,z.prev,z.cur}){
      auto record=[&](const char*tag,int value){if(names)names->push_back(string("patch")+to_string(id)+"_"+tag);u[n++]=uint16_t(clamp(value,0,65535));};
#define R(v) record(#v,v)
      R(v.n);R(v.area);R(v.wh);R(v.cbf);R(v.pred);R(v.last);R(v.sign);R(v.rank);
      R(v.nz);R(v.big);R(v.sg);R(v.gt);R((v.nz*64)/(v.sg+1));R((v.big*64)/(v.gt+1));
      R(2048+v.sx/32);R(2048+v.gx/32);
#undef R
      id++;
    }
    F(z.step);F(z.energy);F(2048+z.budget/8);F(2048+z.rolling[g]/8);F(2048+z.region[g]/8);
    F(z.burst&15);F(z.remaining&15);F(z.lastX);F(z.lastY);F(z.step-z.lastSig);
    F(128+int(a.x)-int(z.lastX));F(128+int(a.y)-int(z.lastY));
    unsigned end=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
    F(128+int(Atg83::bits(end))-int(Atg83::bits(z.prior.last)));
    F((64u*z.cur.nz)/(z.cur.sg+1));F(64u*z.cur.big/(z.cur.nz+1));
    F(s.zero);F(s.one);F(1024+int(s.used[0]>>6)-int(m));F(1024+int(s.used[1]>>6)-int(m));
#undef F
 }
};
