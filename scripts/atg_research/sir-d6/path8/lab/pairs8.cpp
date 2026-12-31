#include "pairs8.hpp"
using namespace split8;
int main(){
 setup();auto v=files("train");auto z=make_unique<Screen[]>(2);
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int i=0;i<2;i++)for(size_t j=i;j<v.size();j+=2)visit(v[j],z[i]);
 Bits b{};
 for(int t=0;t<Roles;t++)for(int k=0;k<K;k++){
  double best=-1;
  for(int m=0;m<6;m++){
   double h[2]{};
   for(int q=0;q<64;q++)h[(q>>m)&1]+=z[0].bins[t][k][q].h+z[1].bins[t][k][q].h;
   if(h[0]*h[1]>best){best=h[0]*h[1];b.f[t][k]=m;}
  }
 }
 p5::save5("path8/work/bits8.raw",&b,sizeof b);
 p5::save5("path8/work/screen8.raw",z.get(),sizeof(Screen)*2);
 auto s=make_unique<Graph[]>(2);
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int i=0;i<2;i++){
  s[i].bits=b;
  for(size_t j=i;j<v.size();j+=2){
   visit(v[j],s[i]);if(j%8==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
  }
 }
 ofstream w("path8/work/pairs8.raw",ios::binary);
 for(int i=0;i<2;i++)w.write((char*)s[i].pairs,sizeof s[i].pairs);
 w.close();assert(w);
}
