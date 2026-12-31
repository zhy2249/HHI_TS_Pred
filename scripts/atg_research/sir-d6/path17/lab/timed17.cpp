#include "clock17.hpp"
#include <omp.h>
using namespace studio17;
template<int F,bool Adjust>void fit(string part,int mode){
 static_assert(F&16);
 auto list=files(part);auto bank=make_unique<Sums17[]>(2*49);
 vector<string>records(list.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int l=0;l<2;l++){
  auto hot=make_unique<Block17[]>(49);
  auto out=bank.get()+l*49;
  explore17::Arc<true,F> p;p.prepare(".");
  for(int idx=l;idx<int(list.size());idx+=2){
   Study d(list[idx],part);int first=0,active=0;double bits=0;
   Stack17 history[49]{};
   auto digest=d.visit(p,[&](auto&u,const Event&e,const Side&,int frame,int q,int y){
    bits+=price[q][y];if(u.writing)return;
    if(first!=frame){std::fill_n(history,49,Stack17{});for(auto&item:history)item.mode=mode;first=frame;}
    auto t=u.t;Stack17&h=history[t];
    int16_t f[W];features(u,e,f);hot[t].charge(f,h,q,y,out[t]);active++;
    int ref=Adjust?q:u.record;
    h.advance(f,1024*y-(ref==512?512:2*ref+1));
   });
   ostringstream o;o<<d.m.id<<','<<active<<','<<setprecision(16)<<bits<<','<<digest<<'\n';records[idx]=o.str();
   if(!(idx%12))cerr<<part<<' '<<F<<' '<<mode<<' '<<idx<<' '<<omp_get_wtime()-start<<endl;
  }
  for(int t=0;t<49;t++)hot[t].flush(out[t]);
 }
 for(int k=0;k<49;k++){
  auto&v=bank[k];auto&q=bank[k+49];
  v.n+=q.n;for(int i=0;i<J;i++){v.grad[i]+=q.grad[i];for(int j=0;j<=i;j++)v.h[i][j]+=q.h[i][j];}
 }
 string key=part+to_string(F)+char(97+mode);
 string s="i,active,bits,hash\n";for(auto&r:records)s+=r;
 p5::save5("path17/work/"+key+".mom",bank.get(),49*sizeof(Sums17));save17("base_"+key,s);
}
int main(int argc,char**argv){
 setup();assert(argc>=3);string part=argv[1];assert(part=="train"||part=="select");
 for(int j=2;j<argc;j++)fit<17,true>(part,stoi(argv[j]));
}
