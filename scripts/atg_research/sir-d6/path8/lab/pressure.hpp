#pragma once
#include "blend8.hpp"
namespace path8{
struct Advice:Blend<Slow,2048>{
 uint16_t shadow=0;
 int drive=0,cancel=0,truth=0,initial=0,raw=0,stepper=0;
 int own[6]{};
 void setup(int id){
  drive=id;Blend::setup(2,id==1?352:256);
 }
 void reset(){
  Blend::reset();cancel=truth=initial=0;
 }
 inline int read(const Atom&a,const Event&e,const Side&s,int tag,bool repeat,int base,int extra){
  if(!repeat){
   cancel=truth=initial=0;
   int t=target(a,tag,true);auto&c=plan.row[t];
   int v=Blend::read(a,e,s,tag,false,base,extra);
   for(int j=0;j<count;j++)own[j]=c.gate[j].weight*st[ptr[j]].value();
   return v;
  }
  return shift;
 }
 void write(int row,int q,int y,bool live){
  int p=q==512?512:2*q+1;
  sum+=innovation(q,y);mass+=p*(1024-p);truth+=innovation(shadow,y);
  cancel+=innovation(row,y);initial++;
  if(live)return;
  int back=fix3::roundi(11LL*mass*shift,18);
  int plain=sum+back;
  for(int j=0;j<count;j++){
   int value=st[ptr[j]].v;
   int self=fix3::roundi(11LL*mass*own[j],26);
   int delta=sum,forget=fix3::roundi(value,9);
   switch(drive){
   case 2:delta=plain;break;
   case 3:delta+=fix3::roundi(back,1);break;
   case 4:delta+=self;break;
   case 5:forget=0;break;
   case 6:forget=fix3::roundi(value,10);break;
   case 7:delta=truth;break;
   case 8:delta=cancel;break;
   case 9:delta+=min(1,initial)*9*shift;break;
   case 10:delta+=fix3::roundi(3*back,2);break;
   case 11:delta+=fix3::roundi(self,1);break;
   }
   int next=clamp(value+fix3::roundi(delta,2)-forget,-32767,32767);
   st[ptr[j]].v=next;raw+=abs(next)==32767;stepper++;
  }
 }
};
}
