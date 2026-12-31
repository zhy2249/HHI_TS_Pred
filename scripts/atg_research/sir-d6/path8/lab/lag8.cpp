#include "pairs8.hpp"
using namespace split8;
constexpr int D=K+Pairs;
struct Project8{float base[K],slope[Pairs][4];};
struct Bin8{double g=0,h=0,f=0;inline void add(const Row&b){
 g+=b.g/1024.;h+=b.h/1048576.;f+=double(b.g)*b.g/1048576.;
}};
struct Charge8{ double u=0,total=0,curv=0,mag=0; int n=0;
 void combine(double g,double h,double f){
  if(h==0)return;
  double d=.5*(g*g-f)/(h+2.);
  u+=d;total+=g*g;curv+=h;mag+=abs(d);n++;
 }
};
struct Measure8{
 Bits bit;const Project8*pr;
 Bin8 stat[Roles][D][4]{};
 Charge8 out[Roles][D]{};
 bool visible[Roles]{};
 void query(const Row&){}
 void charge(const Row&,const Event&,int){}
 void send(const Row&b){
  visible[b.tag]=true;auto*p=stat[b.tag];int z[K];
  for(int k=0;k<K;k++){
   z[k]=(b.value[k]>>bit.f[b.tag][k])&1;
   p[k][z[k]].add(b);
  }
  int t=K;
  for(int i=0;i<K;i++)for(int j=i+1;j<K;j++)p[t++][2*z[i]+z[j]].add(b);
 }
 void reset(){
  for(int t=0;t<Roles;t++)if(visible[t]){
   for(int k=0;k<D;k++){
    double g=0,f=0,h=0;
    for(int j=0;j<(k<K?2:4);j++){
      auto&v=stat[t][k][j];
      double r=k<K?double(j)-pr[t].base[k]:pr[t].slope[k-K][j];
      g+=v.g*r;h+=v.h*r*r;f+=v.f*r*r;v={};
    }
    out[t][k].combine(g,h,f);
   }
   visible[t]=false;
  }
 }
};
int main(){
 setup();auto b=get7<Bits>("path8/work/bits8.raw",1);
 auto p=get7<Project8>("path8/work/project8.dat",Roles);
 auto v=files("train");vector<vector<Charge8>>total(v.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int j=0;j<int(v.size());j++){
  auto z=make_unique<Measure8>();z->bit=b[0];z->pr=p.data();visit(v[j],*z);z->reset();
  for(int t=0;t<Roles;t++)for(int k=0;k<D;k++)total[j].push_back(z->out[t][k]);
  if(j%12==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream f("path8/work/lag8.raw",ios::binary);
 for(auto&v:total)f.write((char*)v.data(),sizeof(Charge8)*v.size());f.close();assert(f);
}
