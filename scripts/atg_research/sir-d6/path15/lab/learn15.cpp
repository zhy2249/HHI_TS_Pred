#include "source15.hpp"
namespace read15{
constexpr int D=40;
struct Moment{
 double n=0,g[D]{},h[D][D]{};
 void add(const double*x,int q,int y){
  n++;double z=prob4(q),b=y-z,a=z*(1.-z);
  for(int j=0;j<D;j++){
   g[j]+=b*x[j];double v=a*x[j];
   #pragma omp simd
   for(int k=0;k<=j;k++)h[j][k]+=v*x[k];
  }
 }
};
template<int F>void trial(string part,string name){
 auto files0=files(part);auto banks=make_unique<Moment[]>(2*Events);vector<string> all(files0.size());
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int l=0;l<2;l++){
  Engine<F>p;p.load(name);
  for(int j=l;j<int(files0.size());j+=2){
   auto&m=files0[j];Input d(m);auto*h=banks.get()+l*Events;
   int n=0;double price0=0;
   auto digest=d.flow(p,[&](auto&u,const Event&e,const Side&s,int q,int y,int){
    price0+=price[q][y];if(u.word.pass())return;
    n++;auto z=u.adapt.slots[0];
    int gv=correction(u,z);int adjusted=clamp(forecast11::up11(gv,8),-4096,4096);
    assert(q==forecast11::project11(u.record,adjusted));
    alignas(32)int16_t a[D+8];double x[D];
    _mm256_store_si256((__m256i*)a,z);
    _mm256_store_si256((__m256i*)(a+16),coords(u));
    _mm_store_si128((__m128i*)(a+32),_mm256_castsi256_si128(current(u,e)));
    for(int i=0;i<D;i++)x[i]=a[i]/32.;
    h[u.word.id].add(x,q,y);
   });
   ostringstream line;line<<m.id<<','<<n<<','<<setprecision(16)<<price0<<','<<digest<<'\n';all[j]=line.str();
   if(j%16==0)cerr<<name<<' '<<F<<' '<<j<<endl;
  }
 }
 string tag=name+"_"+to_string(F)+"_"+part;
 for(int i=0;i<Events;i++){
  Moment&a=banks[i],&b=banks[i+Events];a.n+=b.n;
  for(int j=0;j<D;j++){a.g[j]+=b.g[j];for(int k=0;k<=j;k++)a.h[j][k]+=b.h[j][k];}
 }
 string r="i,n,bits,hash\n";for(auto&s:all)r+=s;
 p5::save5("path15/work/"+tag+".mom",banks.get(),Events*sizeof(Moment));
 p5::save5("path15/tables/"+tag+".csv",r.data(),r.size());
}
}
int main(int argc,char**argv){
 setup();assert(argc>=3);string part=argv[1];assert(part=="train"||part=="select");
 for(int j=2;j<argc;j++){
  string name=argv[j];if(name[0]=='-')read15::trial<8>(part,name.substr(1));
  else if(name[0]=='=')read15::trial<40>(part,name.substr(1));
  else read15::trial<0>(part,name);
 }
}
