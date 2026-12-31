#include "pool7.hpp"
using namespace path7;
int main(){
 setup();Pool7 map;auto v=files("train");
 auto mat=make_unique<Curv7[]>(2*V);
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int c=0;c<2;c++){
  auto a=mat.get()+c*V;
  for(int i=c;i<int(v.size());i+=2){
   Source s(v[i]);vector<Code7>table(s.v.size());int x[V][2*K];
   for(int j=0;j<int(s.v.size());j++){
    if(!s.v[j].w)continue;
    map.visit(s,j,table,x);
    for(unsigned k=s.offset[j];k<s.offset[j+1];k++){
     for(int f=0;f<V;f++)a[f].add(s.flat[k],x[f]);
    }
    map.publish(s,j,table);
   }
   if(!(i%16))cerr<<i<<' '<<omp_get_wtime()<<'\n';
  }
 }
 for(int k=0;k<V;k++)for(int t=0;t<Tasks;t++)for(int i=0;i<=2*K;i++)for(int j=0;j<2*K;j++)mat[k].a[t][i][j]+=mat[k+V].a[t][i][j];
 p5::save5("path7/work/mom7.raw",mat.get(),sizeof(Curv7)*V);
}
