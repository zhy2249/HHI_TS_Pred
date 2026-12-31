#include "field25.hpp"
namespace modular26{
struct Trace{uint16_t index[12];int16_t z[16];};
struct Item{
 uint32_t event;uint16_t src,ctx,g,r,part,u,q,y;int16_t amount,contrast,stage,shift;
 int16_t feed[16],h[16],d[16],decay[16];
};
static_assert(sizeof(Item)==156&&sizeof(Trace)==56);
using namespace span25;
struct Metrics{
 double A[1536][16][16]{},wt[1536]{},frequency[1536]{};
};
void run(){
 double weights[256];ifstream c("path26/work/prices.f64",ios::binary);c.read((char*)weights,sizeof weights);assert(c);
 string prefix="path26/work/train";
 int16_t origin[1536][16];
 ifstream o("path26/work/origin.i16",ios::binary);o.read((char*)origin,sizeof origin);assert(o);
 ifstream f(prefix+".words",ios::binary),d(prefix+".obs",ios::binary);
 Trace t;Item a;long long n=0;
 auto m=make_unique<Metrics>();
 while(d.read((char*)&a,sizeof a)){
  f.read((char*)&t,sizeof t);assert(f&&weights[a.src]>0);
  for(int j=0;j<16;j++){
   int test=t.z[j];for(int i:t.index)test+=origin[i][j];
   assert(a.feed[j]==test);
  }
  double p=a.q==512?.5:(a.q+.5)/512;
  double f1=(a.part>=1&&a.part<=7?.9375:1.)*(abs(int(a.stage))<48);
  double w=weights[a.src]*p*(1.-p)*M_LN2/(2.*(1ULL<<36));
  alignas(64)double v[16],g[16][16];
  for(int j=0;j<16;j++)v[j]=a.d[j]*f1;
  for(int j=0;j<16;j++)for(int k=0;k<16;k++)g[j][k]=w*v[j]*v[k];
  for(int i:t.index){
   m->wt[i]+=w;m->frequency[i]++;
   for(int j=0;j<16;j++){
    #pragma omp simd
    for(int k=0;k<16;k++)m->A[i][j][k]+=g[j][k];
   }
  }
  n++;
 }
 assert(n&&d.eof()&&f.peek()==EOF);cerr<<"normal "<<n<<endl;
 p5::save5("path26/work/influence.bin",m.get(),sizeof(Metrics));
}
}
int main(){modular26::run();}
