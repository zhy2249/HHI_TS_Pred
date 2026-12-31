#include "sense.hpp"
constexpr int K=p5::F5;
using namespace p5;
constexpr int Type=8,C=32;
struct Stat {double n=0,g=0,h=0,exact=0,energy=0;float a=0;};
struct Set{Stat v[Type][K][C];};
int type5(const Entry&e){return e.sign()?e.j-2:min(5,int(e.j));}
inline int group(const Entry&e){
 return e.sign()?16*e.inter()+8*(e.mag>1)+4*(e.comp>0)+2*(e.w+e.h>=48)+int(e.mag>3)
                :16*e.inter()+8*(e.comp>0)+int(e.q/64);
}
void one(const Meta&m,bool fit,Set&memo,Set&base,string&out){
 auto seq=fetch5<Entry>(m,"j");Unit state;
 float aux[K]{};
 for(auto&e:seq){
  if(e.reset())state.reset();
  if(e.sign())continue;state.eval(e,aux);
  int t=type5(e),gr=group(e);
  assert(t>=0&&t<Type&&gr<C);
  float q=prob4(e.q);auto&x=memo.v[t];
  if(state.n)for(int j=0;j<K;j++){
   float s=aux[j];if(!s)continue;
   auto&b=x[j][gr];b.n++;
   b.g+=s*(e.ybit-q);b.h+=s*s*q*(1.-q);
   if(!fit){
    auto&r=base.v[t][j][gr];int z=clamp(int(lround(r.a*s*ticks)),-36,36);
    int row=table0[e.q][48+z];b.exact+=price[e.q][e.ybit]-price[row][e.ybit];b.energy+=s*s;
   }
  }
  state.post(e);
 }
 if(!fit){
  ostringstream w;w<<setprecision(15);
  for(int t=0;t<Type;t++)for(int k=0;k<K;k++){
   double n=0,cost=0,ap=0;
   for(int g=0;g<C;g++){
    auto&b=memo.v[t][k][g];auto a=base.v[t][k][g].a;
    n+=b.n;cost+=b.exact;ap+=a*(b.g-.5*a*b.h)/log(2.);
   }
   w<<m.id<<','<<t<<','<<features[k]<<','<<k<<','<<n<<','<<cost<<','<<ap<<'\n';
  }
  out=w.str();
 }
}
int main(){
 setup();Set fitted{};
 for(string part:{"train","select"}){
  auto rec=files(part);vector<string>res(rec.size());vector<Set>all(rec.size());
  #pragma omp parallel for schedule(dynamic) num_threads(2)
  for(size_t i=0;i<rec.size();i++)one(rec[i],part=="train",all[i],fitted,res[i]);
  if(part=="train"){
   ofstream log("path5/tables/sense_fit.csv");log<<"type,key,group,n,g,h,scale\n";
   for(int t=0;t<Type;t++)for(int j=0;j<K;j++)for(int g=0;g<C;g++){
    auto&b=fitted.v[t][j][g];for(auto&z:all){auto&a=z.v[t][j][g];b.n+=a.n;b.g+=a.g;b.h+=a.h;}
    b.a=clamp(b.g/(b.h+6.),-4.,4.);
    if(b.n)log<<t<<','<<j<<','<<g<<','<<b.n<<','<<b.g<<','<<b.h<<','<<b.a<<'\n';
   }
  }else store5("sense","i,type,description,key,n,saved,proxy",res);
 }
}
