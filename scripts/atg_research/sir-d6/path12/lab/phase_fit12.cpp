#include "observe12.hpp"
#include "phase12.hpp"
using namespace spectral12;
constexpr int MaxD=24;
constexpr int Opt=16,Class=16;
struct Lag12{
 int k,d,n,e,o;
 float z[MaxD]{};
 Lag12(Window12&s,Code t){
  int j=0,n0=0;d=t.a();e=t.inside();k=0;
  o=(d>1)+2*t.inter()+4*t.inside()+8*(t.plane()!=0);
  offsets<3>([&](int x,int y,int l){
   int a=s.val(t.x()+x,t.y()+y),b=s.val(t.x()-x,t.y()-y);
   z[l]=sgn(a)+sgn(b);m[l]=clamp(a,-3,3)+clamp(b,-3,3);if(a||b){k++;n0+=abs(a)>1||abs(b)>1;}j++;
  });n=n0;assert(j==MaxD);
 }
 int m[MaxD]{};
};
struct Filter12{
 float f[MaxD][MaxD]{},g[MaxD]{},diag[MaxD]{},resp=0;
 int K=0,type=0,mode=0;float ridge=0,scale=0;
 void init(int id){
  *this={};
  K=id<4?4:id<8?12:id<12?24:8;
  type=id%4;mode=(id%2);ridge=mode?34.f:12.f;scale=1;
  if(id==12){K=4;type=1;mode=1;ridge=60;}
  if(id==13){K=12;type=1;mode=1;ridge=12;}
  if(id==14){K=4;type=0;mode=0;ridge=4;}
  if(id==15){K=24;type=1;mode=1;ridge=120;}
  for(int j=0;j<K;j++){f[j][j]=1.f/ridge;diag[j]=ridge;}
 }
 float score(const Lag12&x,int sign){
  int cap=K;if(!x.k)return 0;
  alignas(64)float v[MaxD]{},u[MaxD]{};
  for(int k=0;k<cap;k++)v[k]=mode?min(3,x.d)*x.m[k]:x.z[k];
  double p=0,d=1;
  if(type<2){
   for(int k=0;k<cap;k++){
    float z=0;
    #pragma omp simd reduction(+:z)
    for(int j=0;j<cap;j++)z+=v[j]*f[k][j];
    p+=g[k]*v[k];d+=v[k]*z;u[k]=z;
   }
   float a=1.f/d,b=(sign-p)/d;
   for(int k=0;k<cap;k++){
    g[k]+=b*u[k];float m=a*u[k];
    #pragma omp simd
    for(int j=0;j<cap;j++)f[k][j]-=m*u[j];
   }
  }else{
   for(int k=0;k<cap;k++)p+=v[k]*g[k];
   for(int k=0;k<cap;k++){diag[k]+=v[k]*v[k];g[k]+=(sign-p)*v[k]/diag[k];}
  }
  return clamp(float(p),-3.f,3.f);
 }
};
struct Cost{double g=0,h=0,early=0,nom=0;long n=0;};
struct Fit12{
 Cost y[Opt][Class]{};
 void run(const Meta&m,bool fit,int k,ostream&out,const Fit12&w){
  Filter12 st[Opt];auto z=load(m);auto p=make_unique<Window12>();
  for(auto&e:z){
   if(int(e.tu)!=p->id){p->reset(e.tu);for(int j=0;j<Opt;j++)st[j].init(j);}
   int sign=1-2*e.sign();
   auto u=e;u.w2&=~(1u<<16);Lag12 x(*p,u);
   for(int j=0;j<Opt;j++){
    double v=st[j].score(x,sign);assert(isfinite(v));
    auto&r=y[j][x.o];r.g+=v*sign;r.h+=v*v;r.n++;
    if(!fit){
     auto&b=w.y[j][x.o];double m=clamp(b.g/(4+b.h),0.,4.);
     double l=clamp(m*v,-2.,2.);
     double d=(sign*l-log(cosh(l)))/M_LN2;r.nom+=d;if(p->n<16)r.early+=d;
    }
   }
   p->commit(e);
  }
  for(int j=0;j<Opt;j++)for(int t=0;t<Class;t++){
   auto&r=y[j][t];out<<m.id<<','<<j<<','<<t<<','<<r.n<<','<<r.g<<','<<r.h<<','<<r.nom<<','<<r.early<<'\n';
  }
 }
};
int main(){
 Fit12 full{};
 for(string part:{"train","select"}){
  auto list=files(part);vector<Fit12>eval(list.size());vector<string>rows(list.size());
  #pragma omp parallel for num_threads(2) schedule(dynamic)
  for(int i=0;i<int(list.size());i++){
   ostringstream out;out<<setprecision(11);eval[i].run(list[i],part=="train",i,out,full);rows[i]=out.str();if(i%12==0)cerr<<part<<' '<<i<<endl;
  }
  if(part=="train")for(auto&v:eval)for(int i=0;i<Opt;i++)for(int t=0;t<Class;t++){
   auto&q=full.y[i][t];auto&z=v.y[i][t];q.g+=z.g;q.h+=z.h;
  }
  string x="i,j,group,n,g,h,bits,early\n";for(auto&r:rows)x+=r;p5::save5("path12/tables/ml_"+part+".csv",x.data(),x.size());
 }
}
