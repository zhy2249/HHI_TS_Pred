#include "joint29.hpp"
namespace inspect29 {
using namespace pull29;
constexpr int N=80,D=160;
constexpr double scale=M_LN2/4096.;
struct alignas(32) Vector{
 float x[N];
 int start(const Event&e,const Side&s,Reference&r,int q,const pull29::Cell&v,const step28::Chain<8,true>&u){
  quick28::Input f;f.set(e.u,r.amount,r.secondary,e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
  int16_t h[8],feed[16],dir[16];int score=64*r.amount;
  memcpy(h,u.h,16);auto z=r.readvec();memcpy(dir,&z,32);memcpy(feed,&r.feed,32);
  int l=0,c=0;
  for(int i=0;i<8;i++){
   int a=(h[i]+4)>>3;
   score+=a*v.w[i]+f.x[i]*v.correction[i];x[i]=f.x[i]/64.f;x[8+i]=a/64.f;
  }
  for(int j=0;j<16;j++){
   x[16+j]=r.state.h[j]/512.f;x[32+j]=feed[j]/512.f;x[48+j]=dir[j]/64.f;
   l+=r.state.h[j]*dir[j];c+=feed[j]*dir[j];
  }
  x[64]=l*float(M_LN2/262144.);x[65]=c*float(M_LN2/262144.);
  x[66]=r.stage*float(M_LN2/16.)-x[64]-x[65];
  x[67]=prior[r.row]-prior[e.u]-x[1]*float(M_LN2)-r.stage*float(M_LN2/16.);
  x[68]=prior[r.record]-prior[r.row];x[69]=prior[q]-prior[r.record];
  x[70]=x[3]*x[1];x[71]=x[3]*x[2];
  for(int j=0;j<8;j++)x[72+j]=x[3]*x[8+j];
  return score;
 }
 float product(const float*row)const{
  __m256 a=_mm256_setzero_ps(),b=a;
  for(int j=0;j<N;j+=16){a=muladd(row+j,_mm256_load_ps(x+j),a);b=muladd(row+j+8,_mm256_load_ps(x+j+8),b);}
  return sum8(_mm256_add_ps(a,b));
 }
};
struct Gram {
 alignas(32)double h[N][N]{},g[N]{};
 void post(const Vector&v,int now,int q,int y){
  double w=prior27(now);double curvature=w*(1-w);
  double signal=(prior27(q)-w);
  for(int j=0;j<N;j++){
   double u=v.x[j];g[j]+=u*signal;
   auto a=_mm256_set1_pd(curvature*u);
   for(int i=0;i<=j;i+=4){
    auto x=_mm256_cvtps_pd(_mm_load_ps(v.x+i));
    _mm256_store_pd(h[j]+i,_mm256_fmadd_pd(a,x,_mm256_load_pd(h[j]+i)));
   }
  }
 }
};
struct alignas(32) Fit{float x[D][N];};
struct Wallet{double delta=0,teacher=0;Measure measure;};
void run(bool train){
 setup();load();
 string part=train?"train":"select";auto ls=files(part);vector<string>final(ls.size());auto bank=make_unique<Gram[]>(D*2);
 vector<Fit>fit;
 if(!train){
  ifstream f(dir+"front.f32",ios::binary|ios::ate);auto n=f.tellg();assert(n>0&&n%sizeof(Fit)==0);fit.resize(n/sizeof(Fit));f.seekg(0);f.read((char*)fit.data(),n);assert(f);
 }
 double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(static,1)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,part);Reference teacher;teacher.init(d);step28::Chain<8,true>h;
  int last=-1;uint32_t serial=0;int n=0;
  vector<Wallet> ledger(fit.size());Measure base;int idx=0;
  auto close=[&](){if(last!=-1){base.flush();for(auto&l:ledger)l.measure.flush();}};
  auto digest=d.visit(teacher,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
   if(f!=last){h.reset();close();last=f;}
   if(e.role==37){
    base.post(512,y,f==1,true);for(auto&k:ledger)k.measure.post(512,y,f==1,true);return;
   }
   size_t key=lite.slot[e.c];auto&cell=lite.items[key];Vector a;
   unsigned v=serial++*0x9e3779b9u+(m.id+13)*0xa7c5d759u;v=(v^(v>>16))*0x21f0aaadu;
   bool select=!train||((v>>30)==0);
   int score=select?a.start(e,s,u,q,cell,h):0;
   int now=h.predict(cell,e.u,u.amount,u.secondary,e.extra.quality,e.lw,e.lh,e.depth);h.apply(cell,y,u.amount);
   base.post(now,y,f==1,false);if(!select)return;
   assert(now==step28::row(e.u,score));n++;
   if(train){bank[key+omp_get_thread_num()*D].post(a,now,q,y);return;}
   double w=prior27(q);
   for(int j=0;j<fit.size();j++){
    double shift=clamp(double(a.product(fit[j].x[key])),-1.,1.);
    int next=step28::row(e.u,score+lrint(shift/scale));
    auto&k=ledger[j];k.measure.post(next,y,f==1,false);
    k.teacher+=w*(price[now][1]-price[next][1])+(1-w)*(price[now][0]-price[next][0]);
   }
  });close();
  ostringstream o;o<<setprecision(15);
  for(int j=-1;j<int(fit.size());j++){
   auto&w=j<0?base:ledger[j].measure;
   o<<m.id<<','<<j<<','<<n<<','<<digest<<','<<w.digest<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<(j<0?0:ledger[j].teacher)<<'\n';
  }
  final[i]=o.str();if(i%10==0)cerr<<part<<' '<<i<<' '<<omp_get_wtime()-t0<<endl;
 }
 string s="i,case,n,teacher,digest,integer,nominal,first,teacherfit\n";for(auto&x:final)s+=x;
 p5::save5("path29/tables/front_"+part+".csv",s.data(),s.size());
 if(train)p5::save5(dir+"front.f64",bank.get(),2*D*sizeof(Gram));
}
}
int main(int argc,char**argv){assert(argc==2);inspect29::run(string(argv[1])=="train");}
