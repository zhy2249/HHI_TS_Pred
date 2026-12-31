#include "links7.hpp"
using namespace path7;
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 setup();auto list=files(part);auto order=frames(part);vector<string>lines(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t m0=0;m0<list.size();m0++){
  const auto&m=list[m0];Input x(m);Extra side(m);auto v=node5::readnode(node5::nnfile(m.id));auto a=stream(m);
  auto links=make7(v,order.at(m.id),a);vector<Sym>sig(x.n);
  Forecast<true>model;model.load(".");unsigned j=0;double cost=0;uint64_t digest=0;int active=0,st=0;
  for(size_t i=0;i<x.n;i++){
   auto e=x[i];int y=e.y;e.y^=1;
   if(a[i].flags&32)model.reset();
   if(j<v.size()&&v[j].at==i)model.begin(v[j++]);
   auto&s=side[i];int r=model.query(e,s);model.commit(y);
   assert(y==a[i].y&&a[i].task==e.role);
   sig[i]={uint16_t(r),U(task7(e,s)),U(y)};cost+=price[r][y];active+=!!v[j-1].w;
   st+=r!=512;digest=digest*11400714819323198485ULL+r;
  }
  assert(j==v.size());
  p5::save5(dir7(m.id)+".sym",sig.data(),sig.size()*sizeof(Sym));
  p5::save5(dir7(m.id)+".lnk",links.data(),v.size()*sizeof(Link7));
  ostringstream l;l<<setprecision(16)<<m.id<<','<<v.size()<<','<<x.n<<','<<active<<','<<st<<','<<digest<<','<<cost<<'\n';lines[m0]=l.str();
  if(m0%16==0)cerr<<part<<' '<<m0<<'\n';
 }
 ofstream f("path7/tables/record_"+part+".csv");f<<"i,nodes,events,assigned,arithmetic,digest,cost\n";for(auto&l:lines)f<<l;
}
