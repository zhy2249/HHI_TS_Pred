#include "scope34.hpp"
namespace cache34{
struct alignas(64) Gram{
 double a[M][F][B][80]{};
 void add(const Node&r){
  for(int j=0;j<M;j++)for(int h=0;h<F;h++){
   auto*p=a[j][h][r.a.q[h]];
   const float*b=(const float*)&r.fam[j];
   #pragma omp simd
   for(int k=0;k<80;k++)p[k]+=b[k];
  }
 }
};
void compute(string part){
 auto keep=make_unique<Gram[]>(4);
 tape(part,[&](const Meta&m,int id,const Node&r){keep[omp_get_thread_num()*2+(m.cfg=="RA")].add(r);});
 for(int i=0;i<2;i++){
  auto*x=(double*)&keep[i],*y=(double*)&keep[2+i];
  for(int j=0;j<sizeof(Gram)/8;j++)x[j]+=y[j];
 }
 p5::save5("path34/work/"+part+".g",keep.get(),sizeof(Gram)*2);
}
}
int main(){setup();pull29::load();cache34::compute("train");cache34::compute("select");}
