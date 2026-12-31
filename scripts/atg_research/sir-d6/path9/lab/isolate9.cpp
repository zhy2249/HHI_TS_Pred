#include "dual_int.hpp"
#include "view9.hpp"
using namespace future9;
int main(){
 setup();auto a=files("check");vector<string>rows(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t j=0;j<a.size();j++){
  auto&m=a[j];Input x(m);Extra z(m);auto pos=node5::readnode(node5::nnfile(m.id));ostringstream l;l<<setprecision(16);
  for(int k=0;k<7;k++){
   Device t;
   string source=k<=3?"D6_shift_2":k==4?"D6exact":k==5?"D16_0_6":"D6_shift_0";
   t.boot(".","path9/work/"+source+".int",k==0||k==2||k==5?0:6,k==0||k==1?0:128);
   int n=0;double price0=0;uint64_t hash=0;
   for(size_t i=0;i<x.n;i++){
    auto e=x[i];int y=e.y;e.y^=1;if(z[i].flag&32)t.reset();
    if(n<int(pos.size())&&pos[n].at==i)t.begin(pos[n++]);
    int r=t.query(e,z[i]);t.commit(y);price0+=price[r][y];hash=hash*11400714819323198485ULL+r;
   }
   assert(n==int(pos.size())&&!t.hist.ongoing);
   l<<m.id<<','<<k<<','<<price0<<','<<hash<<'\n';
  }
  rows[j]=l.str();if(j%5==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream f("path9/tables/isolate9.csv");f<<"i,mode,bits,digest\n";for(auto&r:rows)f<<r;
}
