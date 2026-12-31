// Isolated service times on chronological event traces. These timings are not DecoderApp CPU time.
#include "observed.hpp"
#include "Atg85.h"
#include <x86intrin.h>
using namespace exp85;
struct Model {
 States s;
 pair<uint16_t,uint16_t> getState()const{return {s.slow[0],s.slow[1]};}
 pair<uint16_t,uint16_t> getStateUsed()const{return {s.used[0],s.used[1]};}
 uint8_t getWinSizes()const{return s.rate;}
 uint8_t getAdaptRateWeight()const{return s.weight;}
};
static inline uint64_t stamp(){
 asm volatile("" ::: "memory");
 _mm_lfence();
 auto v=__rdtsc();
 _mm_lfence();
 asm volatile("" ::: "memory");return v;
}
__attribute__((noinline)) static unsigned evaluate(State &p,unsigned g,unsigned c,unsigned r,unsigned y,const Model&b){
 if(!p.mode)return r;
 if(p.mode==1){
   auto z=AtgE4::row(r,c,p.history,4);
   p.history=AtgE4::advance(p.history,c,y);return z;
 }
 Atg83Direct::Pending cell{};
 if(p.mode==5){
    auto z=Atg84::row84(p,c,r,g,cell);
    cell.finish(y);Atg82::push(p,c,r,y,g);return z;
 }
 auto z=Atg85::request(p,c,r,g,b,cell);
 Atg85::finish(p,c,r,y,g,cell);return z;
}
struct Samples{
 vector<unsigned> v;
 uint64_t n=0,sum=0;
 void add(uint64_t x){v.push_back(unsigned(x));sum+=x;}
};
int main(int argc,char **argv){
 string root=argv[1];
 cout<<"cohort,case,mode,group,name,n,samples,tick_sum,p25,median,p75,p95,row_hash\n";
 for(int t=2;t<argc;++t)for(auto &c:cases(root,argv[t])){
    Samples cost[9][20];
    uint64_t hash[9]={};
    for(int f=0;f<c.frames;f++){
       Picture pic(root,c.key,f);
       constexpr int order[]={0,5,7,1,8};
       for(int k=0;k<5;k++){
          int mode=order[(k+f)%5];
          State p{};p.mode=mode;p.start();
          size_t i=0;
          uint32_t rand=2358731u+f;
          for(auto x:pic.events){
            if(x.ctx==65535)continue;
            if(x.ctx==65534){if(mode==5)p.ep(x.x,1);continue;}
            p.a=pic.view[i];p.evidence=pic.ev[i];
            const Model state{pic.sts[i++]};
            unsigned q=x.st>>6,g=Atg82::families[x.ctx],v;
            rand^=rand<<13;rand^=rand>>17;rand^=rand<<5;
            auto &a=cost[mode][g];++a.n;
            if((rand&15)==0){
              uint64_t start=stamp();
              v=evaluate(p,g,x.ctx,q,x.x,state);
              a.add(stamp()-start);
            }else v=evaluate(p,g,x.ctx,q,x.x,state);
            hash[mode]=hash[mode]*1099511628211ULL+(x.ctx<<10)+v*2+x.x;
          }
          verify(i==pic.view.size(),"missing views");
       }
    }
    for(int mode:{0,1,5,7,8})for(int g=0;g<20;g++){
       auto &a=cost[mode][g];auto &v=a.v;
       if(v.empty())continue;
       sort(v.begin(),v.end());
       cout<<argv[t]<<','<<c.key<<','<<mode<<','<<g<<','<<names[g]<<','<<a.n<<','<<v.size()<<','<<a.sum<<','
           <<v[v.size()/4]<<','<<v[v.size()/2]<<','<<v[3*v.size()/4]<<','<<v[95*v.size()/100]<<','<<hash[mode]<<'\n';
    }
    cout.flush();
 }
}
