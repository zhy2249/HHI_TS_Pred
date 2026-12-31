#include "blend8.hpp"
#include "invoice.hpp"
using namespace path7;
using namespace path8;
template<class Bin>void test(int id,int amp,ostream&o,const Meta&m,const Input&x,const Extra&side,const vector<Spot>&nodes,const vector<fee8::Word>&old,const vector<uint16_t>&empty){
 Joined<Blend<Bin>> z;z.filter.setup(id,amp);z.load(".",2048);
 int loc=0,n=0;uint64_t digest=0;double gain=0,raw=0;
 for(size_t i=0;i<x.n;i++){
  auto e=x[i];auto&w=side[i];if(w.flag&32)z.reset();
  if(loc<int(nodes.size())&&nodes[loc].at==i)z.begin(nodes[loc++]);
  int y=e.y;e.y^=1;int r=z.query(e,w);z.commit(y);
  n+=r!=old[i].q;gain+=price[old[i].q][y]-price[r][y];
  raw+=price[empty[i]][y]-price[r][y];digest=digest*11400714819323198485ULL+r;
 }
 assert(loc==int(nodes.size())&&!z.hist.ongoing);
 auto&f=z.filter;
 o<<m.id<<','<<id<<','<<f.limit*sizeof(Bin)<<','<<amp<<','<<x.n<<','<<gain<<','<<raw<<','<<n<<','<<f.touches<<','<<f.nodes<<','<<f.clips<<','<<digest<<'\n';
}
int main(int argc,char**argv){
 assert(argc==2);string tag=argv[1];assert(tag=="sweep"||tag=="scale");
 auto samples=files("select");setup();vector<string>out(samples.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t j=0;j<samples.size();j++){
  auto&m=samples[j];Input x(m);Extra side(m);auto nodes=node5::readnode(node5::nnfile(m.id));
  auto old=get7<fee8::Word>("path8/work/"+to_string(m.id)+".w",x.n);
  auto empty=get7<uint16_t>("path8/work/"+to_string(m.id)+".plain",x.n);
  ostringstream f;f<<setprecision(16);
  if(tag=="sweep")for(int n=0;n<4;n++){
   test<Slow>(n,256,f,m,x,side,nodes,old,empty);
   test<Short>(4+n,256,f,m,x,side,nodes,old,empty);
   test<Adaptive>(8+n,256,f,m,x,side,nodes,old,empty);
   test<Wide>(12+n,256,f,m,x,side,nodes,old,empty);
  }
  else for(int amp:{160,352,512}){
   test<Slow>(2,amp,f,m,x,side,nodes,old,empty);
   test<Short>(4,amp,f,m,x,side,nodes,old,empty);
   test<Short>(5,amp,f,m,x,side,nodes,old,empty);
   test<Wide>(15,amp,f,m,x,side,nodes,old,empty);
  }
  out[j]=f.str();if(j%5==0)cerr<<m.id<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream f("path8/tables/policy_"+tag+".csv");
 f<<"i,id,bytes,amp,n,delta,value,changes,reads,paths,clips,digest\n";for(auto&r:out)f<<r;
}
