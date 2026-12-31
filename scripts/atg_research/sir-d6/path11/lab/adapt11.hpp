#pragma once
#include "mix11.hpp"
namespace mix11{
using Model11=edge7::Flat9<false,false>;
struct Features11{
 alignas(32)int16_t f[32];
 inline void make(Model11&p,const Event&e,int r){
  int b=e.role==37?0:fix3::scaleof(e.u);
  int m=p.ablation;int z=p.correction;
  f[0]=32;f[1]=clamp(2*b,-96,96);f[2]=clamp(8*z,-96,96);f[3]=clamp((8*p.stage+(p.stage>0)-(p.stage<0))/3,-96,96);
  f[4]=(m&2)?0:clamp((16*p.filter.shift)/3,-96,96);
  f[5]=(m&1)?0:clamp(8*(p.last.step-p.stage),-96,96);f[6]=(m&8)?0:clamp(p.edge.read(p.t,p.map)*8,-96,96);
  f[7]=clamp(16*(fix3::scaleof(r)-fix3::scaleof(p.row)),-96,96);
  alignas(32)int v[8];_mm256_store_si256((__m256i*)v,p.split);
  for(int i=0;i<8;i++)f[8+i]=clamp(fix3::roundi(v[i],10),-96,96);
  alignas(32)int16_t u[16];_mm256_store_si256((__m256i*)u,p.xvec);
  for(int i=0;i<16;i++)f[16+i]=clamp(fix3::roundi(u[i],4),-96,96);
 }
};
struct Impulse{
 int32_t s[32]{},l[32]{},b[32]{};
 int16_t k[32]{};int count=0;
 int read(const Features11&v)const{
  int z=0;for(int h=0;h<32;h++)z+=int(v.f[h])*k[h];return clamp(fix3::roundi(z,8),-4096,4096); // 256 ticks
 }
 void update(const Features11&v,int delta,const int16_t*c,int block){
  for(int h=0;h<32;h++)b[h]+=delta*int(v.f[h]);
  if(++count!=(1<<block))return;count=0;
  for(int h=0;h<32;h++){
   s[h]+=b[h]-fix3::roundi(s[h],6-block);l[h]+=b[h]-fix3::roundi(l[h],12-block);b[h]=0;
   int u=clamp(fix3::roundi(s[h],8),-32767,32767),v=clamp(fix3::roundi(l[h],8),-32767,32767);
   int val=int(c[h])*u+int(c[32+h])*v;
   k[h]=clamp(fix3::roundi(val,9),-32767,32767);
  }
 }
};
inline int predict(int q,int shift,int mode){
 if(!shift)return q;
 if(!mode)return code3(q,fix3::roundi(shift,8));
 int p=q==512?512:2*q+1;
 int a=fix3::roundi(shift*355,9); // logit*4096
 int b=a+fix3::roundi(int64_t(a)*a*(512-p),22);
 int c=fix3::roundi(int64_t(b)*p*(1024-p),22);
 if(q==512)return !c?512:clamp((c<0?256:255)+((c+(c>=0?1:-1))/2),0,511);
 return clamp(q+fix3::roundi(int64_t(b)*p*(1024-p),23),0,511);
}
struct Tuner11{
 int16_t w[49][64]{};
 Impulse state[49]{};
 int block=3,mode=0,adj=0;
 double loss=0,part[3]{};int n=0,changed=0;uint64_t digest=0;
 void load(int off,int k,int power,int fold,int type){
  auto raw=get7<float>("path11/work/group"+to_string(off)+".bin",36*49*64);
  for(int t=0;t<49;t++)for(int i=0;i<64;i++){
   double f=raw[(k*49+t)*64+i];w[t][i]=int16_t(clamp(lround(f*8192.*16/M_LN2*power/16.),-32767L,32767L));
  }
  block=fold;mode=type;
 }
 void reset(){fill_n(state,49,Impulse{});}
 void eval(int t,const Features11&f,int truth,int r,int base,int tag){
  auto&i=state[t];int x=i.read(f);int q=predict(r,x,mode);
  if(mode==2&&x){
   float p0=prob4(r);float y=prior[r]+x*(float(M_LN2)/4096.f);
   q=clamp(int(512/(1+expf(-y))),0,511);if(r==512&&abs(x)<=11)q=512;
  }
  double val=price[base][truth]-price[q][truth];loss+=val;part[tag]+=val;n++;changed+=q!=r;digest=digest*11400714819323198485ULL+q;
  int delta=truth*1024-(r==512?512:2*r+1);
  i.update(f,delta,w[t],block);
 }
};
}
