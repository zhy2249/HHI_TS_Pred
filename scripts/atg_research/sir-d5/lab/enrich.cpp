#include "signals.hpp"
struct Rich{U geo,sp,fr,occupied,shape,quality,split,legal,route,loc,recency,vol;};
struct Token2 {Token t;Rich rich;};
static_assert(sizeof(Token2)==42);
int main(){
 start5();ofstream proof("tables/spatial.csv");proof<<"cid,regular,ep,dispersion,ready\n";
 for(auto&s:panel){
  File f(s.events),tv("work/"+s.key+".tok");
  ofstream out("work/"+s.key+".rich",ios::binary);
  uint16_t sp[24]{},a[21]{},fr[16]{};
  Rich r{};int runs=0,eps=0,regular=0,ready=0,dis=0,age=0,last=37,vol=0,lastPlane=0;
  auto save=[&](const Token&t){Token2 x{t,r};out.write((char*)&x,sizeof x);};
  auto pop=[](int k){return k?32-__builtin_clz(unsigned(k)):0;};
  auto token=[&](){Token t;memcpy(&t,tv.next(sizeof t),sizeof t);return t;};
  while(!f.end()){
   int k=f.byte();
   if(k==255){
    memset(sp,0,sizeof sp);memset(a,0,sizeof a);memset(fr,0,sizeof fr);r=Rich{};runs=0;age=0;vol=0;last=37;lastPlane=0;continue;
   }
   if(k==254)continue;
   if(k>=64){int n=k-64;f.next((n+7)/8);for(int j=0;j<n;j++){auto t=token();assert(t.role==37);save(t);eps++;}continue;}
   if(k==1){memcpy(sp,f.next(48),48);continue;}
   if(k==2){memcpy(a,f.next(42),42);continue;}
   if(k==3){memcpy(fr,f.next(32),32);continue;}
   assert(k==0);
   auto*z=f.next(4);auto t=token();assert(t.c==(word(z)&2047)&&t.y==(word(z)>>11)&&t.u==word(z+2));
   assert(t.role<37&&t.lw==U(a[4])&&t.phase==U(a[0]));
   if(t.role!=last)runs=0;
   if((t.phase!=8||t.plane!=lastPlane)||t.role==30){vol=0;age=0;}
   const int ar=a[4]+a[5];
   r.geo=clamp(8+int(a[4])-int(a[5]),0,15)*8+min(7,ar/2);
   const auto rel=[&](int j){return !sp[j]?0:clamp(4+ar-int(sp[j])-int(sp[j+1]),1,7);};
   r.sp=rel(0)*8+rel(2);
   r.fr=8*min(7,int(fr[10]))+min(7,int(fr[11]));
   r.occupied=8*min(7,(int(sp[18])+int(sp[19]))/2)+min(7,int(sp[22]));
   r.shape=(min(7,int(a[7]))<<3)+min(7,int(a[8]));
   r.quality=32*min(1,int(a[1]))+clamp((int(a[19])-64)/2,0,31);
   r.split=min(7,int(a[9]))*8+min(7,int(a[10]));
   r.legal=min(63,int(a[11]));r.route=min(7,int(a[2])*4+int(a[3]))*8+min(7,int(a[18]));
   r.loc=8*min(7,pop(age))+min(7,pop(vol));
   r.recency=8*min(7,pop(runs))+min(7,pop(t.already));
   r.vol=8*min(7,int(fr[6]))+min(7,int(fr[7]));
   ready+=sp[23]>0;dis+=fr[14]!=0;
   save(t);regular++;
   last=t.role;runs++;lastPlane=t.plane;age++;vol+=t.y;
  }
  assert(tv.end()&&regular==s.n&&out);proof<<s.id<<","<<regular<<","<<eps<<","<<dis<<","<<ready<<"\n";
 }
}
