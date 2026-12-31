#include "trace.h"
#include "E101/Evidence.h"
#include <random>
using namespace e101;
struct Train{Input f;uint16_t y;};
static_assert(sizeof(Train)==2*(Dim+1));
int main(int argc,char**argv){
 verify(argc==3,"train root, tags");string root=argv[1];
 fs::create_directories(root+"/fit");
 auto jobs=pick(root,argv[2]);
 vector<Train> tables[20];uint64_t seen[20]{};
 mt19937 rng(120710);
 for(auto &item:jobs)for(int i=0;i<item.n;i++){
    Trace tr(root,item,i);Memory p{};
    for(unsigned j=0;j<tr.events.size();j++){
       const auto &a=tr.events[j];if(a.c==65534)continue;
       auto&n=tr.metadata(j);unsigned g=families[a.c];
       // Independent of y. Every event, including non-sampled events, advances the state.
       unsigned long total=++seen[g],cap=(g==12||g==13)?1050000:680000;
       unsigned long slot=total<=cap?total-1:uniform_int_distribution<unsigned long>(0,total-1)(rng);
       if(slot<cap){
          if(slot>=tables[g].size())tables[g].emplace_back();
          auto &v=tables[g][slot];materialise(v.f,a,n,p);v.y=a.truth;
       }
       p.observe(a.c,a.r,a.truth);
    }
 }
 ofstream f(root+"/fit/coverage.csv");f<<"g,seen,sample\n";
 for(int g=0;g<20;g++){
    store(root+"/fit/"+to_string(g)+".u16",tables[g]);
    f<<g<<','<<seen[g]<<','<<tables[g].size()<<'\n';
 }
 cout<<"trained events "<<accumulate(seen,seen+20,0ULL)<<endl;
}



