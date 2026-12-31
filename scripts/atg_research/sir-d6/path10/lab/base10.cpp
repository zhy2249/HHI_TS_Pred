#include "integer9.hpp"
#include "flat9.hpp"
#include "view9.hpp"
using namespace future9;
using namespace edge7;
struct Price10 {uint16_t q[2];};
void prep(const Meta&m,ostream&out){
 Flat9<true,false>a;a.boot(".");Flat9<false,false>b;b.boot(".");
 Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));size_t n=0;
 uint64_t key[2]{};int frames=0;double cost[2]{};vector<Price10> prices(x.n);
 for(size_t k=0;k<x.n;k++){
  auto e=x[k];auto&v=s[k];int y=e.y;e.y^=1;
  if(v.flag&32){assert(!a.hist.ongoing&&!b.hist.ongoing);a.reset();b.reset();frames++;}
  if(n<nodes.size()&&nodes[n].at==k){a.begin(nodes[n]);b.begin(nodes[n++]);}
  prices[k].q[0]=a.query(e,v);prices[k].q[1]=b.query(e,v);a.commit(y);b.commit(y);
  for(int h=0;h<2;h++){int q=prices[k].q[h];key[h]=key[h]*11400714819323198485ULL+q;cost[h]+=price[q][y];}
 }
 assert(n==nodes.size()&&m.frames==frames&&!a.hist.ongoing&&!b.hist.ongoing);
 p5::save5("path10/work/"+to_string(m.id)+".q",prices.data(),4*x.n);
 for(int h=0;h<2;h++)out<<m.id<<','<<(h?"Flow8":"Flow4")<<','<<x.n<<','<<frames<<','<<key[h]<<','<<cost[h]<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");auto list=files(part);vector<string> lines(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(list.size());j++){ostringstream f;f<<setprecision(16);prep(list[j],f);lines[j]=f.str();if(j%10==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';}
 ofstream w("path10/tables/base_"+part+".csv");w<<"i,label,n,frames,digest,cost\n";for(auto&s:lines)w<<s;
}
