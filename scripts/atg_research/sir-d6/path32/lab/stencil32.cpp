#include "stencil32.hpp"
using namespace local32;
int main(){
 string report="part,i,planes,significant,amplitude,missSig,missAmp,nst\n";
 for(string part:{"select","train"}){
  auto ls=files(part);vector<string>data(ls.size());
  #pragma omp parallel for num_threads(2)schedule(dynamic)
  for(int i=0;i<ls.size();i++){
   auto&m=ls[i];::Input x(m);Extra s(m);Grid grid;int skip=0;ostringstream o;
   for(int j=0;j<x.n;j++){
    auto&e=x[j];grid.begin(s[j]);
    if(which(e)>=0&&Grid::nst(e))skip++;
    grid.post(e,s[j]);
   }
   assert(!grid.parity);
   o<<part<<','<<m.id<<','<<grid.refreshed<<','<<grid.n0<<','<<grid.n1<<','<<grid.bad0<<','<<grid.bad1<<','<<skip<<'\n';data[i]=o.str();
  }
  for(auto&r:data)report+=r;
 }
 p5::save5("path32/tables/stencil.csv",report.data(),report.size());
}
