#include "read8.hpp"
#include "invoice.hpp"
using namespace path8;
using namespace path7;
int main(int argc,char**argv){
 assert(argc==2);string tag=argv[1];assert(tag=="select"||tag=="train");auto samples=files(tag);setup();
 vector<string> out(samples.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t j=0;j<samples.size();j++){
   auto&m=samples[j];Input x(m);Extra side(m);auto nodes=node5::readnode(node5::nnfile(m.id));
   auto old=get7<fee8::Word>("path8/work/"+to_string(m.id)+".w",x.n);
   auto empty=get7<uint16_t>("path8/work/"+to_string(m.id)+".plain",x.n);
   ostringstream o;o<<setprecision(16);
   for(int mode=-1;mode<12;mode++){
    if(tag=="train"&&mode!=1&&mode!=6)continue;
    Joined<One> z;int idx=mode>=10?(mode==10?1:6):max(mode,0);
    z.filter.setup(idx,mode<10,mode<0?0:256);
    z.load(".",2048);int loc=0;double gain=0,raw=0;uint64_t hash=0;
    for(size_t i=0;i<x.n;i++){
     auto e=x[i];auto&w=side[i];if(w.flag&32)z.reset();
     if(loc<int(nodes.size())&&nodes[loc].at==i)z.begin(nodes[loc++]);
     int y=e.y;e.y^=1;int r=z.query(e,w);
     if(mode<0)assert(r==empty[i]);
     z.commit(y);gain+=price[old[i].q][y]-price[r][y];
     raw+=price[empty[i]][y]-price[r][y];hash=hash*11400714819323198485ULL+r;
    }
    assert(loc==int(nodes.size())&&!z.hist.ongoing);
    auto&f=z.filter;
    o<<m.id<<','<<mode<<','<<f.level<<','<<f.bound<<','<<x.n<<','<<gain<<','<<raw<<','<<f.reads<<','<<f.moves<<','<<f.clipped<<','<<f.peak<<','<<hash<<'\n';
   }
   out[j]=o.str();if(j%6==0)cerr<<m.id<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream f("path8/tables/route_"+tag+".csv");
 f<<"i,mode,scope,budget,n,delta,value,reads,moves,clip,peak,digest\n";for(auto&r:out)f<<r;
}
