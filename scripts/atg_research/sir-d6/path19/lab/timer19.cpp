#include "measure18.hpp"
#include "run18.hpp"
#include "fast19.hpp"
#include <sched.h>
static inline double stamp(){
 timespec t;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);return t.tv_sec+1.e-9*t.tv_nsec;
}
struct Charge{
 uint64_t dig; double time; long long count;
};
template<class Model> __attribute__((noinline)) Charge run(const Study&d,int code){
 Model m;m.prepare(".");if constexpr(!is_same_v<Model,direct18::Wave>)m.switches(code/10);
 auto start=stamp();
 auto dig=d.visit(m,[](auto&,const Event&,const Side&,int,int,int){});
 return {dig,(stamp()-start)*1e9/d.x.n,(long long)d.x.n};
}
int main(int argc,char**argv){
 assert(argc==2);setup();
 vector<int>codes={0,3,13,14,23,33};using Fn=Charge(*)(const Study&,int);
 Fn f[]={run<direct18::Wave>,run<path19::Light>,run<path19::Light>,run<path19::Push>,run<path19::Light>,run<path19::Flag>};
 auto list=files("select");
 string text="i,cycle,order,code,core,n,ns,hash\n";
 for(auto&item:list){
  bool timed=item.id==32||item.id==35||item.id==62||item.id==65||item.id==86||item.id==88||item.id==117||item.id==120;
  int n=timed?6:0;
  Study d(item,"select");ostringstream out;out<<setprecision(16);
  for(int cycle=0;cycle<=n;cycle++){
   int rank=0;
   for(int j:{0,1,5,2,4,3}){
    int k=cycle==0?j:(cycle+5+(item.cfg=="RA"?-j:j))%6;
    auto v=f[k](d,codes[k]);
    out<<item.id<<','<<cycle<<','<<rank++<<','<<codes[k]<<','<<sched_getcpu()<<','<<v.count<<','<<v.time<<','<<v.dig<<'\n';
   }
  }
  text+=out.str();cerr<<item.id<<' '<<n<<endl;
 }
 p5::save5("path19/tables/"+string(argv[1])+".csv",text.data(),text.size());
}
