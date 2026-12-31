#pragma once
#include "schedule25.hpp"
namespace chart25{
using namespace span25;
constexpr int dynamic[8]={32,16,3,2,16,8,32,32};
constexpr int cap[8]={6,6,6,6,6,6,5,6};
inline int entry(const U*z,int j){return z[j]&~dynamic[j];}
inline const U*addr(const run16::Tape&t,int at){return t.data->kept.v.data()+t.offset[at];}
struct Pair{int x,y;};
inline Pair pairScore(const run16::Tape&t,const Split21&d,const U*z,int k){
 int a=0,b=0;
 for(int i=0;i<8;i++){
  const auto&q=t.t.rows[261+i];assert(z[i]<64);
  int val=q.bias+q.m[min(k-1,3)]*t.model[0][261+i][z[i]];
  a+=val;b+=d.mask[13][i]*val;
 }
 return {clamp(a,-192,192),clamp(b,-192,192)};
}
struct Audit{
 U first[8]{},prev[8]{};
 int s1=0,r1=0,raw=0,id=0,started=0,n=0;
 struct Rec{
  int count=0,change=0,changed=0,delay=0,bit0=0,lastId=0,lastRaw=0,current=0;
  int flip[8]{},used[8]{},countByWord[256]{};
  long long level=0,step=0;
 }cell[8];
 int k=0;bool ends=true;
 void check(const U*x,const Event&e,const Side&v,int sum,int side,int y){
  int j=v.val[12];assert(j==1||(k==j-1&&!ends));k=j;ends=!y||j==7;
  if(j==1){memcpy(first,x,8);started++;s1=sum;r1=side;}
  auto&r=cell[j];r.count++;n++;
  if(j>1){
   int change=0;
   for(int t=0;t<8;t++){
    if(entry(x,t)!=entry(first,t))r.used[t]++;
    if(x[t]!=first[t])r.flip[t]++;
    if(x[t]!=prev[t])change|=1<<t;
   }
   r.countByWord[change]++;
   r.change+=sum!=s1;r.changed+=side!=r1;r.delay+=change!=0;
   r.step+=abs(sum-s1);r.level+=abs(side-r1);
   r.bit0+=x[2]&1;
   r.lastId+=(((x[2]&1)!=0)!=(id-int(e.c)<=-138))||(((x[7]&32)!=0)!=(2*id+3<=516));
   r.current+=(((x[3]&2)!=0)!=(e.c<=556))||(((x[6]&32)!=0)!=(e.u<=356));
   r.lastRaw+=(((x[0]&32)!=0)!=(raw-int(e.u)<=182))||(((x[2]&2)!=0)!=(raw-int(e.u)<=1))||(((x[5]&8)!=0)!=(raw-int(e.u)<=79));
  }
  raw=e.u;id=e.c;memcpy(prev,x,8);
 }
};
}
