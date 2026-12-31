#include "arc.hpp"
using namespace a4x;
constexpr Block4 bank[]={
 {"Anchor",Zero},{"Sub16",Band4},{"Sub64",Band8},{"A32",Map32},{"A64",Map64},{"A128",Map128},{"A256",Map256},{"A384",Map384},{"A512",Map512},
 {"F10",Zero,10},{"F16",Map16,10},{"F64",Map64,10},{"F128",Map128,10},{"F256",Map256,10},{"F384",Map384,10},{"F512",Map512,10},
 {"A128other",Map128,38,2},{"A128regular",Map128,38,3}};
template<bool Four>
void test(const Data4&m,ostream&out){
 Online<Four> net;net.load("path3/work");
 constexpr int N=sizeof(bank)/sizeof(Block4);auto comp=make_unique<Link[]>(N);
 for(int i=0;i<int(m.raw.n);i++){
  auto&e=m.raw[i];auto&s=m.side[i];
  if(s.flag&32){net.reset();for(int n=0;n<N;n++)comp[n].reset();}
  Atom a{};a.set(e,s);int ref=m.pr[i];
  if(a.pass()){for(int n=0;n<N;n++)comp[n].digest=comp[n].digest*11400714819323198485ULL+512;continue;}
  __m256i b{};int tick=net.net.query(net.state,a,b);
  int k=phase4(e,s),u=(e.role==37?512:e.u);
  for(int n=0;n<N;n++)comp[n].test(bank[n],a,e.role,k,u,tick,ref);
  net.net.write(net.state,a,b,e.y);
 }
 for(int n=0;n<N;n++){
  auto&z=comp[n];assert(!z.path.open);
  for(int g=0;g<49;g++){
    out<<m.m.id<<','<<bank[n].name<<','<<(Four?4:8)<<','<<bank[n].mode<<','<<bank[n].def.n<<','<<g<<','<<z.events[g]<<','<<z.commits[g]<<','<<z.change[g]<<','<<z.diff[g]<<','<<z.delta[g]<<','<<z.digest<<'\n';
  }
 }
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");
 auto task=files(part);vector<string>w(task.size());
 #pragma omp parallel for num_threads(3) schedule(dynamic)
 for(size_t k=0;k<task.size();k++){
  Data4 data(task[k]);ostringstream s;s<<setprecision(16);
  test<false>(data,s);test<true>(data,s);
  w[k]=s.str();if(k%5==0)cerr<<part<<' '<<k<<'\n';
 }
 writeLines("arc_"+part,"i,label,width,base,slots,task,n,commits,changed,gain,total,digest",w);
}
