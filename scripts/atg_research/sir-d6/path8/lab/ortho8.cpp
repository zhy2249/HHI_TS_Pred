#include "direction8.hpp"
using namespace variation;
int main(){
 setup();auto v=files("train");
 auto spec=get7<Pack>("path8/work/directions.bin",Roles);auto layout=get7<U>("path8/work/seed8.bin",Roles*Choices);
 auto trials=make_unique<Trial[]>(2);
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int tid=0;tid<2;tid++){
  auto&t=trials[tid];t.v=&spec;t.layout=&layout;
  for(int j=tid;j<int(v.size());j+=2){visit<true>(v[j],t);if(j%10==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';}
 }
 ofstream f("path8/work/orthogonal.raw",ios::binary);
 for(int k=0;k<2;k++)f.write((char*)trials[k].gram,sizeof trials[k].gram);
 f.close();assert(f);
}
