#include "node7.hpp"
using namespace path7;
int main(){
 setup();auto v=files("train");
 auto bank=make_unique<Matrix[]>(2*Rel);
 #pragma omp parallel for schedule(static) num_threads(2)
 for(int c=0;c<2;c++){
  auto mat=bank.get()+c*Rel;
  for(int i=c;i<int(v.size());i+=2){
   auto&m=v[i];Source a(m);
   for(int j=0;j<int(a.v.size());j++){
    if(!a.v[j].w)continue;
    for(int k=0;k<Rel;k++){
     Sparse q;if(a.features(q,j,k)<0)continue;
     for(auto t=a.offset[j];t<a.offset[j+1];t++)mat[k].train(a.flat[t],q);
    }
   }
   if(i%8==0)cerr<<i<<' '<<omp_get_wtime()<<'\n';
  }
 }
 for(int k=0;k<Rel;k++)for(int t=0;t<Tasks;t++)for(int i=0;i<=D;i++)for(int j=0;j<D;j++)bank[k].v[t][i][j]+=bank[k+Rel].v[t][i][j];
 p5::save5("path7/work/gram7.raw",bank.get(),sizeof(Matrix)*Rel);
}
