#pragma once
#include "engine8.hpp"
namespace path8 {
struct Addr8{uint16_t at;U left,right,ix,iy,kind;int8_t weight,power[4];};
static_assert(sizeof(Addr8)==12);
template<bool Large>struct Coding8{
 enum { Limit=Large?2048:512,Items=Large?246:135,FileBytes=Large?796:518 };
 Addr8 addr[Items]{};
 U start[Roles+1]{};
 int16_t v[Limit]{};
 uint16_t where[6]{};int8_t scale[6]{};
 int delta=0,mass=0,shift=0,used=0;
 void load(const string&root,uint64_t hash=0){
  U data[FileBytes]{};
  ifstream r(root+(Large?"/path8/work/Proj4.dat":"/path8/work/Proj1.dat"),ios::binary);
  r.read((char*)data,sizeof data);if(!r||r.peek()!=EOF)throw runtime_error("bad model length");
  uint64_t id=0;for(U c:data)id=id*65599+c;
  if(hash&&hash!=id)throw runtime_error("wrong projection model");
  auto check=[](bool x){if(!x)throw runtime_error("inconsistent model");};
  int b=19,n=0,end=0;
  auto get=[&](){check(b<FileBytes);return int(data[b++]);};
  for(int t=0;t<Roles;t++){
   int a=t*3;int total=(((unsigned(data[a/8])+(unsigned(data[a/8+1])<<8))>>(a%8))&7);
   start[t]=n;check(total<=6&&n+total<=Items);
   for(int j=0;j<total;j++){
    auto&x=addr[n++];x.at=end;int op=get();
    if(op<6*Key){
     x.kind=op%6;x.left=op/6;end+=slots(x.kind);
    }else if(op>=160&&op<181){
     x.kind=6;x.left=op-160;int z=get();x.ix=z>>5;
     int g=z&31;check(x.ix<6&&g<=16);
     x.power[0]=-g;x.power[1]=16-g;end++;
    }else{
     check(op>=192&&op<213);x.kind=7;x.left=op-192;
     int a0=get();x.right=a0>>3;x.iy=a0&7;
     int k=get();k+=get()<<8;k+=get()<<16;x.ix=k&7;
     check(x.right<21&&x.ix<6&&x.iy<6);
     for(int u=0;u<4;u++){
      k>>=u?5:3;int z=k&31;check(z<=16);x.power[u]=(u==0||u==3)?z:-z;
     }
     end++;
    }
    int c=get();x.weight=int8_t(c<128?c:c-256);
   }
  }
  start[Roles]=n;check(n==Items&&end==Limit&&b==FileBytes);
 }
 void reset(){fill_n(v,Limit,0);used=delta=mass=shift=0;}
 inline int read(const Atom&a,const Event&e,const Side&,int tag,bool rep,int,int){
  if(rep)return shift;
  const int g=target(a,tag,true),k=start[g];used=start[g+1]-k;
  int out=0;delta=mass=0;
  for(int j=0;j<used;j++){
   const auto&i=addr[k+j];int loc=i.at;const int b=get8(a,i.left,e);
   int sign=16;
   if(i.kind<6)loc+=compact(b,i.kind);
   else{
    int slot=(b>>i.ix)&1;
    if(i.kind==7)slot=slot*2+((get8(a,i.right,e)>>i.iy)&1);
    sign=i.power[slot];
   }
   where[j]=loc;scale[j]=sign;
   int val=fix3::roundi(v[loc],5);
   out+=i.weight*fix3::roundi(val*sign,4);
  }
  return shift=clamp(fix3::roundi(out,8),-24,24);
 }
 inline void write(int,int q,int bit,bool live){
  if(!used)return;
  int p=q==512?512:2*q+1;
  delta+=1024*bit-p;mass+=p*(1024-p);
  if(live)return;
  // Aggregate the path curvature before a single feedback update.
  int x=delta+fix3::roundi(11LL*mass*shift,18);
  for(int i=0;i<used;i++){
   auto&u=v[where[i]];
   int step=fix3::roundi(fix3::roundi(x*scale[i],4),2);
   u=int16_t(clamp(int(u)+step-fix3::roundi(u,9),-32767,32767));
  }
 }
};
template<bool Large>struct Reader8:edge7::Joined<Coding8<Large>>{
 void load(const string&root,uint64_t fold=0,uint64_t edge=0,uint64_t hash=0){
  this->filter.load(root,hash);
  edge7::Joined<Coding8<Large>>::load(root,2048,fold,edge);
 }
};
}
