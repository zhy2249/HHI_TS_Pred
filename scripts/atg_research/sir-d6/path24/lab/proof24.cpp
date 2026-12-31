#include "link23.hpp"
#include "mapped24.hpp"
#include "route24.hpp"
using namespace mapped24;
int main(){
 int ctr=0,fix=0,edge=0,ties=0,ep=0;uint32_t mn=1u<<30,mx=0;double worst=0;int wU=0,wK=0;
 ostringstream out;out<<"k,tests,fix,rem0,linearWrong,quadWrong,quadAbs,maxAbs\n";
 for(int k=-96;k<=96;k++){
  unsigned exact=0,rec=0,li=0,qu=0,ma=0;long long sum=0;
  for(int u=0;u<512;u++){
   int a=link23::ArcCore<2,1,true>::mergeRow(u,k);
   auto p=parts(u,k);
   auto plain=(uint64_t(p.n)<<9)/p.d;
   assert(a==plain&&row(u,k)==a&&p.eval()==a);
   assert(p.low()<=a&&a-p.low()<=1);
   if(a!=p.low()){fix++;rec++;}
   mn=min(mn,p.d);mx=max(mx,p.d);ctr++;
   if(!((uint64_t(p.n)<<9)%p.d)){ties++;exact++;}
   if(row(511-u,-k)+a!=511)edge++;
   unsigned power=31-__builtin_clz(p.d);uint64_t g=seeds[(p.d>>(power-4))&15];unsigned h=(g*p.d+(1u<<power)-1)>>power;
   unsigned b=(g*((1<<17)-h))>>16;
   double e=512.*p.n/p.d-double(uint64_t(p.n)*b)/(1ULL<<(power+7));
   assert(e>=-1.e-7&&e<.51);
   if(e>worst){worst=e;wU=u;wK=k;}
   li+=a!=route24::linear(u,k);
   unsigned dif=abs(int(a)-route24::quadratic(u,k));qu+=dif!=0;ma=max(ma,dif);sum+=dif;
  }
  if(abs(k)<=48){assert(row(512,k)==code3(512,k));ep++;}
  out<<k<<",512,"<<rec<<','<<exact<<','<<li<<','<<qu<<','<<sum<<','<<ma<<'\n';
 }
 auto text=out.str();p5::save5("path24/tables/division.csv",text.data(),text.size());
 cout<<ctr<<" fix "<<fix<<" ties "<<ties<<" asym "<<edge<<" ep "<<ep<<" d "<<mn<<' '<<mx<<" worst "<<setprecision(15)<<worst<<" at "<<wU<<' '<<wK<<endl;
}
