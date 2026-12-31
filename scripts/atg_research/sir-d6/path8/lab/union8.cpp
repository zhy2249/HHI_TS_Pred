#include "union8.hpp"
#include "address8.hpp"
using namespace path7;
using namespace path8;
int main(){
 setup();auto samples=files("select");addr8::Tables book;vector<string>lines(samples.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t j=0;j<samples.size();j++){
  auto&m=samples[j];Input x(m);Extra side(m);auto nodes=node5::readnode(node5::nnfile(m.id));
  auto old=get7<fee8::Word>("path8/work/"+to_string(m.id)+".w",x.n);addr8::Addresses traits(m);
  ostringstream f;f<<setprecision(16);
  for(int mode=0;mode<12;mode++){
   Joined<Union8> z;z.filter.setup(mode);z.load(".",2048);int loc=0;uint64_t hash=0;
   double gain=0,unit[38]{};int n=0;traits.k=0;
   for(size_t i=0;i<x.n;i++){
    auto e=x[i];auto&w=side[i];if(w.flag&32)z.reset();
    if(loc<int(nodes.size())&&nodes[loc].at==i)z.begin(nodes[loc++]);
    int y=e.y;e.y^=1;
    z.filter.arr=traits.mem.data()+traits.k;
    if(!mode)traits.read(book,e);else traits.k+=e.role==37?0:addr8::widths[st2::family[e.c]];
    int r=z.query(e,w);z.commit(y);n+=r!=old[i].q;
    double d=price[old[i].q][y]-price[r][y];gain+=d;unit[e.role]+=d;
    hash=hash*11400714819323198485ULL+r;
   }
   assert(traits.k==traits.mem.size()&&!z.hist.ongoing&&loc==int(nodes.size()));
   auto&v=z.filter;
   f<<m.id<<','<<mode<<','<<v.limit*2<<','<<x.n<<','<<gain<<','<<n<<','<<v.count<<','<<v.visit<<','<<v.clip<<','<<v.loads<<','<<v.old<<','<<hash;
   for(auto k:unit)f<<','<<k;f<<'\n';
  }
  lines[j]=f.str();if(j%4==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream f("path8/tables/union8.csv");
 f<<"i,id,bytes,n,delta,changes,states,paths,clips,loads,from567,digest";for(int k=0;k<38;k++)f<<",r"<<k;f<<'\n';
 for(auto&q:lines)f<<q;
}
