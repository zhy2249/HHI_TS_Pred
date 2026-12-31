#include "runtime.hpp"
int main(){
 fix3::Bin b{};
 static_assert(sizeof(fix3::Bin)==28);
 for(int i=1;i<=17;i++){
  auto z=fix3::project(b,256,256,0);int r=code3(256,z.step);
  if(i==1||i==8||i==9||i==16||i==17)cout<<i<<" shift "<<z.step<<" r "<<r<<" dc "<<b.active.dc<<" pending "<<b.pending.dc<<"\n";
  assert(r==(i==17?267:256));assert(z.x==0);
  fix3::observe(b,z,r,i<=8);
  if(i==8){assert(b.pending.dc==150&&b.sum==1022&&b.h==511);}
 }
 int h=128,ctx=256,v=128,u=64,k=3,a=192;
 int tick=rnd(v*(ctx+h),14);
 int target=u-rnd(ctx*k,2),next=target+rnd(a*(h-target),8);
 cout<<"tick "<<tick<<" target "<<target<<" next "<<next<<"\n";
 assert(tick==3&&target==-128&&next==64);
 for(int i=1;i<=100000;i++){
  auto z=fix3::project(b,i&511,511-(i&511),i%97-48);
  int r=code3(511-(i&511),z.step);
  fix3::observe(b,z,r,(i%3)==0);
 }
 for(int p:{4,8})if(p==4){
  Lift<true> v4;v4.init({"Profile4",4,4,1.f});
 }else{Lift<false> v8;v8.init({"Profile8",4,8,1.f});}
 cout<<"State "<<sizeof(State)<<" B, bank "<<sizeof(fix3::Bank<38>)<<"/"<<sizeof(fix3::Bank<10>)<<" B, object "<<sizeof(Online<false>)<<"/"<<sizeof(Online<true>)<<" B\n";
}
