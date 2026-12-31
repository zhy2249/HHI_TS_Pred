#include "dataset17.hpp"
using namespace learn17;
struct alignas(64) StateVector17{float x[16]{};};
struct Dual{StateVector17 v[2]{};};
struct Tape{
 Dual state{};float e[4]{},mass[4]{};
};
struct Weight{
 Dual w,rate;
};
struct Batch{
 double g[2][16]{},h[2][16]{},dr[2][16]{};
 double loss=0;uint64_t n=0,clips=0;
};
constexpr float scaling17=355.f/4194304.f;
static inline float predictor(const R&r,const StateVector17&b){
 float y=0;
 #pragma omp simd reduction(+:y)
 for(int j=0;j<16;j++)y+=r.v[j]*b.x[j];
 int q=r.raw&1023;float p=q==512?.5f:(q+.5f)/512.f;
 return p/(p+(1-p)*expf(-clamp(y/32,-8.f,8.f)));
}
void observe(const Weight&k,const R*a,int n,vector<Tape>&u,Batch&out){
 Dual h{};int count=(n+3)/4;
 u.resize(count);
 double loss=0;
 for(int t=0;t<count;t++){
  auto&rec=u[t];rec.state=h;StateVector17 b,delta;
  for(int j=0;j<16;j++)b.x[j]=k.w.v[0].x[j]*h.v[0].x[j]+k.w.v[1].x[j]*h.v[1].x[j];
  int last=min(n-4*t,4);
  for(int l=0;l<last;l++){
   auto&r=a[t*4+l];float p=predictor(r,b);float e=float(r.raw>>10)-p;
   rec.e[l]=e;rec.mass[l]=p*(1-p);loss-=log((r.raw>>10)?p:1.-p);
   for(int j=0;j<16;j++)delta.x[j]+=r.v[j]*(e/512);
  }
  for(int q=0;q<2;q++)for(int j=0;j<16;j++)h.v[q].x[j]=clamp((1.-k.rate.v[q].x[j])*h.v[q].x[j]+delta.x[j],-16.,16.);
 }
 out.loss+=loss;out.n+=n;
 Dual adj{},grad{},rgrad{},mass{};
 for(int t=count-1;t>=0;t--){
  auto&rec=u[t];int last=min(n-4*t,4);
  StateVector17 p,back,diag;
  for(int j=0;j<16;j++){
   float v=0;
   for(int q=0;q<2;q++){
    float m=t+1==count?0:u[t+1].state.v[q].x[j];auto&d=adj.v[q].x[j];
    if(abs(m)>=16){d=0;out.clips++;}
    v+=d;rgrad.v[q].x[j]-=rec.state.v[q].x[j]*d;
   }
   p.x[j]=v;
  }
  for(int l=0;l<last;l++){
   const auto&r=a[t*4+l];
   float v=0;
   #pragma omp simd reduction(+:v)
   for(int j=0;j<16;j++)v+=r.v[j]*p.x[j];
   float h=rec.mass[l],d=(rec.e[l]-h*(v/512))/32;
   for(int j=0;j<16;j++){float x=r.v[j];back.x[j]+=d*x;diag.x[j]+=x*x*(h/1024);}
  }
  for(int q=0;q<2;q++)for(int j=0;j<16;j++){
   float x=rec.state.v[q].x[j];
   grad.v[q].x[j]+=x*back.x[j];
   mass.v[q].x[j]+=x*x*diag.x[j];
   adj.v[q].x[j]=(1.f-k.rate.v[q].x[j])*adj.v[q].x[j]+k.w.v[q].x[j]*back.x[j];
  }
 }
 for(int q=0;q<2;q++)for(int j=0;j<16;j++){
  out.g[q][j]+=grad.v[q].x[j];out.dr[q][j]+=rgrad.v[q].x[j];out.h[q][j]+=mass.v[q].x[j];
 }
}
Weight initial(const Control&v,int mode){
 Weight r{};
 for(int q=0;q<2;q++)for(int j=0;j<16;j++){
  float fast=1.25f*scaling17*max(0,int(v.w[0][j])),slow=1.25f*scaling17*max(0,int(v.w[1][j]));
  r.w.v[q].x[j]=mode<2?(q?slow:fast):(q?0.f:fast+slow);
  r.rate.v[q].x[j]=mode<2?(q?1.f/2048:1.f/32):(q?1.f/2048:1.f/256);
 }
 return r;
}
double exact(const Weight&w,const Set&x,int t,Batch&out){
 vector<Tape>u;
 for(auto&r:x.seq[t])observe(w,x.items.get()+r.start,int(r.size),u,out);
 return out.loss;
}
void update(Weight&w,const Batch&d,int mode,int epoch){
 for(int q=0;q<2;q++)for(int i=0;i<16;i++){
  if(mode>=2&&q==1)continue;
  auto&b=w.w.v[q].x[i];auto&rho=w.rate.v[q].x[i];double var=d.h[q][i];
  double prior=(q?128.:4.)+.01*var;
  double grad=d.g[q][i]-b*prior;
  double dx=clamp(.52*grad/(var+prior),-.12,.12);
  if(mode){
   double u=d.dr[q][i]*rho;
   double step=clamp(.65*u/(2.+var*double(b)*b*.5),-.35,.35);
   rho=clamp(rho*exp(step),1./32768.,.25);
  }
  b=clamp(b+dx,0.,2.5);
 }
}
void checkgrad(){
 mt19937 rng(243);Weight w{};
 for(int q=0;q<2;q++)for(int j=0;j<16;j++){w.w.v[q].x[j]=.01f+.0007f*(rng()%100);w.rate.v[q].x[j]=.04f+.001f*(rng()%20);}
 vector<R>z(101);
 for(auto&r:z){r.raw=128+(rng()%256)+1024*(rng()%2);for(auto&b:r.v)b=int(rng()%85)-42;}
 vector<Tape>u;Batch d;observe(w,z.data(),int(z.size()),u,d);
 int tests=0;double largest=0;
 for(int q=0;q<2;q++)for(int j=0;j<16;j++)for(int k=0;k<2;k++){
  double est=k?d.dr[q][j]:d.g[q][j];double loss[2]{};double delta=.001;
  for(int m=0;m<2;m++){auto b=w;(k?b.rate:b.w).v[q].x[j]+=(m?delta:-delta);Batch f;observe(b,z.data(),int(z.size()),u,f);loss[m]=f.loss;}
  double real=(loss[0]-loss[1])/(2*delta);largest=max(largest,abs(real-est));tests++;
  assert(abs(real-est)<.008+.005*abs(est));
 }
 cout<<tests<<" central differences, max "<<largest<<endl;
}
int main(int argc,char**argv){
 setup();checkgrad();if(argc==1)return 0;
 string code=argv[1];int n=stoi(argv[2]),epochs=stoi(argv[3]);assert(code=="17a"||code=="19a");auto p=readPlan(code,n);
 string tag=code+"_"+to_string(n);
 double begin=omp_get_wtime();Set data;if(code=="17a")data.capture<17>(p);else data.capture<19>(p);
 cerr<<"ready "<<tag<<' '<<omp_get_wtime()-begin<<endl;
 for(int pos=4;pos<argc;pos++){
  int mode=stoi(argv[pos]);auto prefix="path17/work/model_"+tag+"_"+to_string(mode);
  vector<Weight> states;array<Weight,49>w;for(int t=0;t<49;t++)w[t]=initial(p.c[t],mode);
  ostringstream log;log<<setprecision(16)<<"epoch,mode,t,n,nats,clips\n";
  for(int epoch=0;epoch<=epochs;epoch++){
   states.insert(states.end(),w.begin(),w.end());array<Batch,49>obs{};
   #pragma omp parallel for schedule(dynamic) num_threads(2)
   for(int t=0;t<49;t++){
    exact(w[t],data,t,obs[t]);
    update(w[t],obs[t],mode,epoch);
   }
   double l=0;uint64_t cnt=0;
   for(int t=0;t<49;t++){
    auto&d=obs[t];l+=d.loss;cnt+=d.n;
    log<<epoch<<','<<mode<<','<<t<<','<<d.n<<','<<d.loss<<','<<d.clips<<'\n';
   }
   assert(cnt==data.n);
   cerr<<mode<<' '<<epoch<<' '<<setprecision(12)<<l<<' '<<omp_get_wtime()-begin<<endl;
   p5::save5(prefix+".fp",states.data(),states.size()*sizeof(Weight));
   save17("fit_"+tag+"_"+to_string(mode),log.str());
  }
 }
}
