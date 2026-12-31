#include "cluster.hpp"
using namespace p5;
using namespace node5;
string collect(const Meta&m){
 auto v=readnode(nnfile(m.id));Input x(m);Extra z(m);auto q=fetch5<uint16_t>(m,"p");assert(q.size()==x.n);
 List out;out.blocks.reserve(v.size());out.items.reserve(6*v.size());
 int active=0,ignored=0;long double cost=0,skip=0;
 int histogram[U5];fill_n(histogram,U5,-1);
 for(size_t l=0;l<v.size();l++){
  auto&s=v[l];int b=s.at,e=l+1==v.size()?x.n:v[l+1].at;
  assert(b<e);Atom5 a{};a.id=m.id;a.inter=min(1,int(s.inter));
  encode(a.key,s);int first=out.items.size();
  for(int k=b;k<e;k++){
   int tag=task5(x[k],z[k]);double p=prob4(q[k]);int y=x[k].y;
   assert(tag<U5);if(tag<0||!s.w){skip+=price[q[k]][y];ignored++;continue;}
   cost+=price[q[k]][y];active++;
   int&t=histogram[tag];if(t<first){t=out.items.size();out.items.push_back({0,0,uint16_t(tag),0});a.n++;}
   auto&item=out.items[t];item.g+=y-p;item.h+=p*(1-p);item.n++;
  }
  if(a.n)out.blocks.push_back(a);
 }
 out.write(m);ostringstream w;w<<setprecision(16)<<m.id<<','<<v.size()<<','<<x.n<<','<<active<<','<<ignored<<','<<out.blocks.size()<<','<<out.items.size()<<','<<cost<<','<<skip<<'\n';return w.str();
}
int main(int argc,char**argv){
 setup();assert(argc==2);auto rec=files(argv[1]);vector<string>z(rec.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t k=0;k<rec.size();k++)z[k]=collect(rec[k]);
 store5("cluster_"+string(argv[1]),"i,nodes,n,used,other,sites,terms,cost,skip",z);
}
