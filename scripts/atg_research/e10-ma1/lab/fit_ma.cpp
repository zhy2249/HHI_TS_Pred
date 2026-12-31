#include "E10Probability.h"
#include "ma_solver.inc"
#include "ma_cost.inc"
#include <chrono>
#include <cstdint>
using namespace cabacmodel;
using namespace std;
struct Token {uint32_t i;uint16_t word,first;int16_t bias;int8_t slot;uint8_t count;};
struct Records final:Load{
 vector<Token> b;
 vector<pair<uint32_t,double>> stops;
 Records(const Layout &l,const Scores &s):Load(l,s){b.reserve(24500000);}
 void start()override{}
 void align()override{throw runtime_error("unregistered alignment");}
 void nonterminal()override{throw runtime_error("unregistered stop");}
 void finish(uint64_t ep,unsigned bytes)override{
  require(ep<0xffffffff,"end");b.push_back({unsigned(ep),0,65535,0,-1,0});
 }
 void regular(const Bin &h)override{
   unsigned a=h.size?h.hits[0].index/64:0;
   b.push_back({unsigned(family[a].samples.size()),uint16_t(h.raw+512*h.truth),uint16_t(a),int16_t(h.bias),int8_t(h.slot),uint8_t(h.size)});
   Load::regular(h);
 }
};
struct Cost{double bits=0,bytes=0;};
Cost cost(const Records&q,const Scores&w,unsigned g){
 uint32_t pos=0;Cost v;
 array<e10::Moment,6> fb{};
 for(auto [end,factor]:q.stops){
  Range range{};long long n=0,m=0;
  for(;pos<end;pos++){
   const auto&t=q.b[pos];
   if(t.first==65535){n+=range.j+7;m+=range.bytes(t.i);fb={};range={};continue;}
   unsigned r=t.word&511,y=t.word>>9,chosen=r;
   if(t.count){
    int d=t.bias;
    auto &a=q.family[t.first].addresses;
    for(int j=0;j<t.count;j++){
     int k=t.first+j;
     d+=int(q.layout.scale[k])*int(w[k*64+a[j][t.i]]);
    }
    if(g==1)chosen=e10::oddsRow(r,clamp(48+d,0,96));
    if(g==3)chosen=e10::oddsRow(r,clamp(194+d,0,384)>>2);
    if(g==2){
     int z=t.slot<0?d:fb[t.slot].restore(d);
     chosen=e10::parallel(r,z);
     if(t.slot>=0)fb[t.slot].observe(clamp(d,-24,24),chosen,y);
    }
    if(chosen>511)throw runtime_error("range");
   }
   range.step(chosen,y);
  }
  v.bits+=n*factor;v.bytes+=m*factor;
 }
 return v;
}
int main(int argc,char**argv){
 require(argc==2,"group");unsigned g=stoi(argv[1]);string str=to_string(g);
 Settings cfg;cfg.group=g;cfg.passes=6;cfg.integerPasses=1;cfg.ridge=2.;cfg.smooth=180.;
 auto samples=manifest("../metadata/"+str+"_fit.tsv",g);require(samples.size()==32,"fit only");balance(samples,g);
 const Layout layout(g);const Scores zero=neutralWeights(g);
 Records data(layout,zero);
 for(auto &s:samples){
  require(s.split=="train"&&s.seed==e10weights::original(g),"source");
  data.weight=s.weight;visit(s,g,data);
  data.stops.emplace_back(data.b.size(),s.weight);
 }
 cerr<<time(nullptr)<<" ready "<<g<<" active "<<data.bins<<" terms "<<data.terms<<" size "<<data.b.size()<<endl;
 const Cost init=cost(data,zero,g);
 ifstream cf("../metadata/"+str+"_restriction.txt"); int id;
 ofstream log("../models/g"+str+"_steps.csv");log<<"group,id,step,bits_before,bits_after,bytes_before,bytes_after,accepted\n"<<setprecision(16);
 while(cf>>id){
   for(int j=0;j<int(tables(g));j++)require(bool(cf>>keep[j])&&keep[j]<=63,"restriction");
   for(auto &a:data.family)for(auto &r:a.samples)r.sum=0;
   ColdSolver solver(cfg,layout,data);
   for(unsigned pass=0;pass<cfg.passes;pass++)solver.sweep(pass,false);
   auto w=zero;
   auto c=init;
   auto accept=[&](Scores x,string step){
    for(int j=0;j<int(tables(g));j++)for(int k=0;k<64;k++)
     if(x[j*64+k]!=x[j*64+(k&keep[j])])throw runtime_error("forbidden key");
    auto d=cost(data,x,g);
    bool ok=d.bits<c.bits&&d.bytes<=c.bytes;
    log<<g<<','<<id<<','<<step<<','<<c.bits<<','<<d.bits<<','<<c.bytes<<','<<d.bytes<<','<<ok<<endl;
    if(ok){w.swap(x);c=d;}
   };
   accept(solver.project(),"rounded");solver.sweep(cfg.passes,true);accept(solver.rounded(),"integer");
   Model final;final.weights(g)=w;
   ofstream model("../models/"+str+"_"+to_string(id)+".inl");
   model<<final.serialize();model.close();require(bool(model),"write failed");
   cerr<<time(nullptr)<<" fitted "<<g<<" id "<<id<<" bits "<<setprecision(11)<<init.bits<<" -> "<<c.bits<<endl;
 }
}
