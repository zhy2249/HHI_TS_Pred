#include "scope34.hpp"
namespace cache34 {
constexpr int T=12;
constexpr int field[T]={59,61,65,27,29,50,56,51,54,55,48,62};
constexpr int begin[T+1]={0,16,32,64,96,128,144,160,176,192,208,224,240};
constexpr int V=240;
struct alignas(64) Matrix{
 double v[V][V][M][64];
 inline void add(const Node&r){
  unsigned key[T];
  for(int j=0;j<T;j++){
   key[j]=cache34::begin[j]+r.a.q[field[j]];assert(key[j]<cache34::begin[j+1]);
  }
  for(int j=0;j<T;j++)for(int k=0;k<=j;k++){
   auto*head=v[key[j]][key[k]];
   for(int t=0;t<M;t++){
    auto*x=head[t];auto*q=&r.fam[t].h[0][0];
    #pragma omp simd
    for(int g=0;g<64;g++)x[g]+=q[g];
   }
  }
 }
};
void compute(string part){
 auto p=make_unique<Matrix[]>(4);
 tape(part,[&](const Meta&m,int id,const Node&r){p[omp_get_thread_num()*2+(m.cfg=="RA")].add(r);});
 for(int j=0;j<2;j++){
  auto*x=(double*)&p[j],*y=(double*)&p[2+j];
  for(int k=0;k<sizeof(Matrix)/8;k++)x[k]+=y[k];
 }
 p5::save5("path34/work/"+part+".cross",p.get(),2*sizeof(Matrix));
}
}
int main(){setup();pull29::load();cache34::compute("select");cache34::compute("train");}
