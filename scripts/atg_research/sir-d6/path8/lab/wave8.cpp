#include "transfer8.hpp"
using namespace wave8;
struct Coef{float w[B][Fx];};
int main(){
 setup();auto list=files("select");
 for(int mode=0;mode<3;mode++){
  auto vec=get7<Coef>("path8/work/transfer"+to_string(mode)+".f",40);
  vector<string>out(list.size());
  #pragma omp parallel for schedule(dynamic) num_threads(2)
  for(int j=0;j<int(list.size());j++){
   auto&m=list[j];auto z=marks::load(m);auto v=get7<wave8::Index>(file8(m.id,mode),z.size());
   int n[2]{},changed[2][40]{};double gain[2][40]{};
   for(size_t k=0;k<v.size();k++){
    auto&p=v[k];auto&b=z[k];assert(p.x==b.x()&&p.y==b.y()&&p.w==b.w()&&p.h==b.h());
    auto x=project(b,p);int t=x.ep;n[t]++;
    for(int f=0;f<40;f++){
     double u=0;
     for(int i=0;i<Fx;i++)u+=x.x[i]*vec[f].w[x.t][i];
     int tick=clamp(int(lround(u*16/log(2.))),-36,36);int q=table0[512][tick+48];
     changed[t][f]+=q!=512;gain[t][f]+=1.-price[q][x.y];
    }
   }
   ostringstream s;s<<setprecision(16);
   for(int f=0;f<40;f++)for(int t=0;t<2;t++)s<<m.id<<','<<f<<','<<t<<','<<n[t]<<','<<changed[t][f]<<','<<gain[t][f]<<'\n';
   out[j]=s.str();
  }
  ofstream f("path8/tables/phase"+to_string(mode)+".csv");f<<"i,id,inside,n,changed,bits\n";
  for(auto&l:out)f<<l;
 }
}
