#include "small17.hpp"
#include "engine17.hpp"
#include "flows17.hpp"
using namespace studio17;
struct Result17{double dur;uint64_t hash;double cost;int bytes;};
static double timestamp(){
 timespec t;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);return t.tv_sec+1e-9*t.tv_nsec;
}
template<class P> __attribute__((noinline)) Result17 run(const Study&d){
 P p;p.prepare(".");double bits=0;
 auto t=timestamp();
 auto h=d.visit(p,[&](auto&u,const Event&,const Side&,int,int q,int y){bits+=price[q][y];});
 return {timestamp()-t,h,bits,int(sizeof p)};
}
int main(){
 setup();auto list=files("select");
 using call=Result17(*)(const Study&);
 call f[]={run<fold16::Small15>,run<live17::Pair>,run<pack17::Pair>,run<live17::Lean>,run<pack17::Lean>,run<live17::One>,run<pack17::One>};
 string labels[]={"Sum384","Pair17","Pair17","Lean17","Lean17","One17","One17"};
 string header="i,method,label,cycle,order,n,cpu,hash,price,bytes\n";ostringstream o;o<<setprecision(16);
 for(auto&v:list){
  Study d(v,"select");
  int budget=(v.id==32||v.id==35||v.id==62||v.id==65||v.id==86||v.id==88||v.id==117||v.id==120)?7:0;
  for(int cycle=0;cycle<=budget;cycle++){
   Result17 r[7];int i=0;
   for(int j:{0,1,6,2,5,3,4}){
    int t=cycle?(7+cycle-1+(v.cfg=="RA"?-j:j))%7:j;r[t]=f[t](d);
    o<<v.id<<','<<t<<','<<labels[t]<<','<<cycle<<','<<i++<<','<<d.x.n<<','<<r[t].dur<<','<<r[t].hash<<','<<r[t].cost<<','<<r[t].bytes<<'\n';
   }
   for(int k=1;k<7;k+=2)assert(r[k].hash==r[k+1].hash&&r[k].cost==r[k+1].cost);
  }
  cerr<<v.id<<' '<<budget<<' '<<timestamp()<<endl;
 }
 auto a=header+o.str();save17("cost",a);
}
