#include "contrast.hpp"
#include <omp.h>
template<bool small>void eval(const vector<Plan>&v,ostream&out,const vector<Meta>&cases,bool freeze){
 for(const auto&opt:v){
  if(freeze){
   Transfer<small> export0;export0.freeze(opt);
  }
  Transfer<small> net;net.restore(opt);
  vector<string> result(cases.size());
  #pragma omp parallel for schedule(dynamic) num_threads(3)
  for(unsigned k=0;k<cases.size();k++){
   auto&m=cases[k];Input a(m);Extra ex(m);State s;array<double,38>base{},delta{},cost{};array<int,38>n{};
   uint64_t digest=0;
   for(unsigned i=0;i<a.n;i++){
    if(!i||a[i-1].seq!=a[i].seq)s.reset();
    auto&e=a[i];Atom x{};x.set(e,ex[i]);__m256i u=_mm256_setzero_si256();
    int r=net.query(s,x,u);int c=e.role;
    n[c]++;base[c]+=price[c==37?512:e.u][e.y]-price[x.r][e.y];delta[c]+=price[x.r][e.y]-price[r][e.y];cost[c]+=price[r][e.y];
    digest=digest*11400714819323198485ULL+unsigned(r);net.commit(s,x,u,e.y);
   }
   ostringstream z;z<<setprecision(16);
   for(int j=0;j<38;j++)z<<m.id<<','<<opt.code<<','<<(small?4:8)<<','<<j<<','<<n[j]<<','<<base[j]<<','<<delta[j]<<','<<cost[j]<<','<<digest<<'\n';
   result[k]=z.str();
  }
  for(auto&q:result)out<<q;
  out.flush();cerr<<opt.code<<' '<<small<<" "<<omp_get_wtime()<<endl;
 }
}
int main(int argc,char**argv){
 setup();assert(argc==3);string part=argv[1],which=argv[2];assert(part=="select"||part=="check");
 auto v=readPlan("path2/work/"+which+".list");
 ifstream f("work/"+part+".txt");vector<Meta>z;Meta m;while(m.next(f))z.push_back(m);assert(z.size()==(part=="select"?25:35));
 ofstream out("path2/tables/"+which+"_"+part+".csv");out<<"i,code,prec,role,n,base,delta,cost,digest\n";
 eval<true>(v,out,z,part=="select");eval<false>(v,out,z,part=="select");
}
