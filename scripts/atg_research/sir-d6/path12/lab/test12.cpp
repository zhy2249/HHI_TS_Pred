#include "observe12.hpp"
#include "spectral12.hpp"
using namespace spectral12;
struct Matrix{
 double g[F12]{},H[F12][F12]{},n=0;
 void add(const Point12&z){
  n++;
  for(int i=0;i<F12;i++){
   if(z.f[i]==0)continue;
   g[i]+=z.f[i]*(z.y?-1:1);
   #pragma omp simd
   for(int j=0;j<=i;j++)H[i][j]+=z.f[i]*z.f[j];
  }
 }
};
struct Gain{
 double before=0,end=0,aux=0,all=0,n=0,active=0,tail=0;
 void add(const Point12&z,const float*w){
  float a=0;for(int i=0;i<F12;i++)a+=w[i]*z.f[i];
  double d=clamp(a,-2.0f,2.0f);
  double s=(d*(1-2*z.y)-log(cosh(d)))/M_LN2;
  n++;active+=a!=0;all+=s;
  if(z.slot>=8)aux+=s;else before+=s;
  if(z.size<16)end+=s;else tail+=s;
 }
};
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 auto sets=files(part);vector<string>text(sets.size());
 auto w=part=="train"?vector<float>():path7::get7<float>("path12/work/lag.weights",16*S12*F12);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(sets.size());i++){
  auto&m=sets[i];ostringstream out;out<<setprecision(12);
  if(part=="train"){
   auto Z=make_unique<Matrix[]>(S12);signs12(m,[&](auto&z){Z[z.slot].add(z);});
   p5::save5("path12/work/"+to_string(m.id)+".lag",Z.get(),S12*sizeof(Matrix));
  }else{
   Gain q[16]{};signs12(m,[&](auto&z){for(int t=0;t<16;t++)q[t].add(z,w.data()+(S12*t+z.slot)*F12);});
   for(int j=0;j<16;j++){auto&z=q[j];out<<m.id<<','<<j<<','<<z.n<<','<<z.active;for(double g:{z.before,z.aux,z.end,z.tail,z.all})out<<','<<g*100/m.bits;out<<'\n';}
  }
  text[i]=out.str();
 }
 if(part=="select"){
  string s="i,j,n,active,outside,inside,early,late,gain\n";for(auto&r:text)s+=r;
  p5::save5("path12/tables/sign_charges.csv",s.data(),s.size());
 }
}
