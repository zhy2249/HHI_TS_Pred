#include "fit8.hpp"
using namespace path8;
using namespace path7;
int main(){
 setup();auto v=files("check");vector<string>out(v.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t b=0;b<v.size();b++){
  auto&m=v[b];Input x(m);Extra side(m);auto p=node5::readnode(node5::nnfile(m.id));ostringstream s;s<<setprecision(16);
  for(int id:{7,17})for(int test=0;test<6;test++){
   int use=id-(test>=4?(test==4?6:3):0);Joined<Mixed> r;r.filter.setup(use);r.load(".",2048);
   if(test>0&&test<4)for(auto&u:r.filter.plan.row)for(int k=0;k<u.count;k++){
    auto&d=u.gate[k];if(d.k>=22&&(test==3||(test==1&&d.k<26)||(test==2&&d.k>=26)))d.weight=0;
   }
   int j=0;uint64_t h=0;double paid=0;
   for(size_t i=0;i<x.n;i++){
    auto e=x[i];int y=e.y;e.y^=1;
    if(side[i].flag&32)r.reset();
    if(j<int(p.size())&&p[j].at==i)r.begin(p[j++]);
    int row=r.query(e,side[i]);r.commit(y);
    h=h*11400714819323198485ULL+unsigned(row);paid+=price[row][y];
   }
   assert(j==int(p.size())&&!r.hist.ongoing);
   s<<m.id<<','<<(id==7?"Proj1":"Proj4")<<','<<test<<','<<use<<','<<h<<','<<paid<<'\n';
  }
  out[b]=s.str();if(b%6==0)cerr<<b<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream o("path8/tables/ablation.csv");o<<"i,label,mode,fit,digest,cost\n";for(auto&u:out)o<<u;
}
