#pragma once
#include "atom.hpp"
inline int grade6(int v){return (v>=-2048)+(v>=-768)+(v>=-256)+(v>=0)+(v>=256)+(v>=768)+(v>=2048);}
struct Suffix{
 int seen=0,ones=0,gt=0,group=0,implicit=0,prevRun=0,lastHit=0;
 int hazard=0,gtBudget=0;
 int bin[3][2]{},limit[3][2]{};
 void begin(unsigned flags){
  if(flags&32)*this={};
  if(flags&7){memset(bin,0,sizeof bin);memset(limit,0,sizeof limit);}
  if(flags&8)seen=ones=gt=lastHit=prevRun=hazard=gtBudget=0;
  if(flags&16)group=0;
 }
 void finish(const Event&e,const Side&s){
  int g=e.role;
  if(g==10||g==11){
   int j=e.plane-1,d=g-10;assert(j>=0&&j<3);bin[j][d]=s.val[7+d]+e.y;limit[j][d]=s.val[9+d];
  }
  if(g==30)group=1;
  if(g==31){
   hazard+=1024*e.y-int(e.r*2+1);seen++;ones+=e.y;prevRun++;
   if(e.y){lastHit=prevRun;prevRun=0;}
  }
  if(g==13){
   if(s.val[13]){seen++;ones++;prevRun=0;lastHit=1;}
   gtBudget+=1024*e.y-int(e.r*2+1);gt+=e.y;
  }
 }
};
constexpr int Kinds=4,Left=(6+Kinds*6)*64,Right=Reads,Read=Left,Write=Left+Right,Gate=Write+Events*2,Rows=Gate+Events*2;
struct Item:Atom{
 U alt[6]{};U phase=0;
 int code(int j,bool phys)const{
  if(j<6)return j*64+key[j];
  if(phys&&phase)return (6*phase+j)*64+alt[j-6];
  return (6*kind+j)*64+key[j];
 }
 void init(const Event&e,const Side&s,const Suffix&h){
  Atom::set(e,s);
  auto*t=s.val;
  if(e.role>=10&&e.role<=12){
   phase=3;int k=(t[6]==1||t[6]==3)?0:1;int l=t[7+k],m=t[9+k],u=t[8-k],v=t[10-k];
   assert(l<=m&&u<=v&&s.line>=4327&&s.line<=4419&&t[6]>=1&&t[6]<=4);
   // Position within continuation interval, width and the partial projection that is already visible
   alt[0]=pack(l,m-l);alt[1]=pack(m/2,v/2);alt[2]=pack(3+m-v,3+l-u);
   alt[3]=pack(quant(u,v),logbin(l));alt[4]=pack(t[3],t[6]+t[11]*4);
   int prev=e.plane==1?0:h.bin[0][k];
   alt[5]=pack(prev,3+l-prev);
  }else if(which(e)>=0){
   phase=1;int x=t[2],y=t[3],u=t[4],v=t[5],n=t[8],g=t[9],step=t[6],tot=u+v,d=x+y;
   int w=t[0],h0=t[1];
   alt[0]=pack(3+x-u,3+y-v);
   alt[1]=pack(step/2,min(5,n)+((h.group&&!n)?6:0));
   alt[2]=pack(quant(d,tot),logbin(t[11]));
   alt[3]=pack(g,n);
   alt[4]=pack(logbin(w-1),logbin(h0-1));
   alt[5]=pack(grade6(h.hazard),grade6(h.gtBudget));
  }else if(e.role==30){
   phase=1;alt[0]=pack(logbin(t[4]),logbin(t[5]));alt[1]=pack(logbin(h.seen),logbin(h.ones));
   alt[2]=pack(logbin(t[4]+t[5]),quant(t[4],t[4]+t[5]));alt[3]=pack(logbin(h.gt),logbin(h.ones));
   alt[4]=pack(logbin(t[0]-1),logbin(t[1]-1));alt[5]=pack(grade6(h.hazard),grade6(h.gtBudget));
  }
  for(auto x:alt)assert(x<64);
 }
};
