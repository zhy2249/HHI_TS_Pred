#include "samples23.hpp"
namespace pool23{
struct alignas(64) Dual{Vec h[2];};
struct Batch23{Dual z;float err[4],grad[4],mass[4];};
struct Result{
 double score=0,loss=0;
 double g[3][16]{},curv[3][16]{},b[G23]{},c[G23]{};
 uint64_t n=0,clipped=0;
};
struct Model{
 Params p;
 uint8_t mask[47][16];
 void init(int id){
  ifstream f("path23/work/sparse.f32",ios::binary);static_assert(sizeof(Params)==2640*4);
  f.seekg(sizeof(Params)*id);
  f.read((char*)&p,sizeof p);assert(f);
  ifstream m("path23/work/routing.keys",ios::binary);m.seekg(sizeof(mask)*id);m.read((char*)mask,sizeof mask);assert(m);
 }
};
inline float prob(int q){return q==512?.5f:(q+.5f)/512;}
template<int Mode>void observe23(const Weights&w,const float*dc,const Input*r,int n,vector<Batch23>&path,Result&out){
 constexpr float leak[2]={Mode==3?1./256:1./32,1./2048};
 Dual h{};const int cnt=(n+3)/4;path.resize(cnt);
 for(int t=0;t<cnt;t++){
  auto&log=path[t];log.z=h;
  Vec b{},v{};
  for(int j=0;j<16;j++)b.f[j]=w.intercept.f[j]+w.gains[0].f[j]*h.h[0].f[j]+w.gains[1].f[j]*h.h[1].f[j];
  int len=min(4,n-4*t);
  for(int i=0;i<len;i++){
   const auto&x=r[t*4+i];float dot=0;
   #pragma omp simd reduction(+:dot)
   for(int j=0;j<16;j++)dot+=x.f[j]*b.f[j];
   float z=dot*(1.f/32)+dc[x.id]+x.fine*(355.f/(1<<21));
   float p0=prob(x.raw&1023),p=p0/(p0+(1-p0)*expf(-clamp(z,-8.f,8.f)));
   int y=x.raw>>10;
   log.err[i]=y-p;
   log.grad[i]=.85f*float(y)+.15f*prob(x.target)-p;
   log.mass[i]=p*(1-p);
   out.score+=double(log.grad[i])*z;
   out.loss-=logf(y?p:1-p);out.n++;
   for(int j=0;j<16;j++)v.f[j]+=x.f[j]*(log.err[i]*(1.f/512));
  }
  for(int a=0;a<2;a++)for(int j=0;j<16;j++)h.h[a].f[j]=clamp((1.f-leak[a])*h.h[a].f[j]+v.f[j],-16.f,16.f);
 }
 Dual adj{};Vec g[3]{},H[3]{};
 for(int t=cnt-1;t>=0;t--){
  const auto&r0=path[t];Vec total{},msg{},curv{};
  for(int a=0;a<2;a++)for(int j=0;j<16;j++){
   auto v=t+1==cnt?0.f:path[t+1].z.h[a].f[j];
   if(abs(v)>=16){adj.h[a].f[j]=0;out.clipped++;}
   total.f[j]+=adj.h[a].f[j];
  }
  for(int i=0;i<min(4,n-4*t);i++){
   auto&x=r[t*4+i];float dot=0;
   #pragma omp simd reduction(+:dot)
   for(int j=0;j<16;j++)dot+=x.f[j]*total.f[j];
   float d=r0.grad[i]-r0.mass[i]*(dot*(1.f/512));
   out.b[x.id]+=d;out.c[x.id]+=r0.mass[i];
   for(int j=0;j<16;j++){
    float p=x.f[j]*(1.f/32);
    msg.f[j]+=d*p;curv.f[j]+=r0.mass[i]*p*p;
   }
  }
  for(int j=0;j<16;j++){g[0].f[j]+=msg.f[j];H[0].f[j]+=curv.f[j];}
  for(int a=0;a<2;a++)for(int j=0;j<16;j++){
   float v=r0.z.h[a].f[j];g[a+1].f[j]+=v*msg.f[j];H[a+1].f[j]+=v*v*curv.f[j];
   adj.h[a].f[j]=(1.f-leak[a])*adj.h[a].f[j]+msg.f[j]*w.gains[a].f[j];
  }
 }
 for(int a=0;a<3;a++)for(int j=0;j<16;j++){out.g[a][j]+=g[a].f[j];out.curv[a][j]+=H[a].f[j];}
}
struct Update {
 Params store{};
 void step(int it,Model&w,int t,const Result&r,int mode){
  for(int a=0;a<3;a++)for(int j=0;j<16;j++){
   auto&v=(a?w.p.task[t].gains[a-1]:w.p.task[t].intercept).f[j];
   auto&m=(a?store.task[t].gains[a-1]:store.task[t].intercept).f[j];
   int slot=w.mask[t][j];bool dup=false;
   for(int i=0;i<j;i++)dup|=(w.mask[t][i]&31)==(slot&31);
   if(slot==255||(a==0&&dup)||(a&&slot/32!=a-1)){v=0;continue;}
   const double H=r.curv[a][j];double prior=(a==0?140.:a==1?8.:80.)+.001*H;
   double d=(r.g[a][j]-prior*v)/(prior+H);
   double rate=a==0?.13:a==1?.46:.54;
   double lim=a==0?.013:a==1?.16:.055;
   m=.33f*m+clamp(rate*d,-lim,lim);
   v=clamp(v+m,a==0?-.17f:0.f,a==0?.17f:a==1?1.37f:.34f);
  }
 }
};
void train(Store&data,int id,int mode,int epochs){
 Model w;w.init(id);Update opt{};
 auto base="pulse_"+to_string(id)+"_"+to_string(mode);
 double begin=omp_get_wtime();vector<Params>states;
 if(mode==3)for(auto&row:w.p.task){
  for(int j=0;j<16;j++)row.gains[0].f[j]=.42f*row.gains[0].f[j]+row.gains[1].f[j];
  row.gains[1]={};
 }
 if(mode!=1)fill_n(w.p.dc,G23,0.f);
 if(mode==2)for(auto&row:w.p.task)row.intercept={};
 vector<Input>temp[2];vector<Batch23>path[2];ostringstream text;
 text<<"id,mode,epoch,task,active,loss,clipped\n"<<setprecision(15);
 for(int it=0;it<=epochs;it++){
  states.push_back(w.p);auto all=make_unique<Result[]>(47);
  #pragma omp parallel for schedule(dynamic)num_threads(2)
  for(int g=0;g<47;g++){
   auto&src=temp[omp_get_thread_num()];auto&trace=path[omp_get_thread_num()];
   for(auto u:data.chunks[g]){
    src.resize(u.n);
    for(unsigned j=0;j<u.n;j++){
     auto&a=data.data[u.offset+j];auto&b=src[j];b.id=a.id;b.raw=a.raw;b.target=a.target;b.fine=a.fine;
     for(int k=0;k<16;k++)b.f[k]=w.mask[g][k]==255?0:a.f[w.mask[g][k]&31];
    }
    if(mode==3)observe23<3>(w.p.task[g],w.p.dc,src.data(),int(u.n),trace,all[g]);
    else observe23<0>(w.p.task[g],w.p.dc,src.data(),int(u.n),trace,all[g]);
   }
   opt.step(it,w,g,all[g],mode);
  }
  double loss=0;int64_t cnt=0;
  for(int i=0;i<47;i++){
   const auto&r=all[i];loss+=r.loss;cnt+=r.n;text<<id<<','<<mode<<','<<it<<','<<i<<','<<r.n<<','<<r.loss<<','<<r.clipped<<'\n';
  }
  if(mode==1)for(int k=0;k<G23;k++){
   double grad=-180.*w.p.dc[k],h=180.;
   for(int i=0;i<47;i++){grad+=all[i].b[k];h+=all[i].c[k];}
   w.p.dc[k]=clamp(w.p.dc[k]+.38*grad/h,-.35,.35);
  }
  assert(cnt==int64_t(data.active)&&isfinite(loss));
  cerr<<base<<" "<<it<<" "<<setprecision(14)<<loss<<" seconds "<<omp_get_wtime()-begin<<endl;
  p5::save5("path23/work/"+base+".f32",states.data(),sizeof(Params)*states.size());
  auto s=text.str();p5::save5("path23/tables/"+base+".csv",s.data(),s.size());
 }
}
}
int main(int argc,char**argv){
 using namespace pool23;assert(argc>1);setup();Store s;s.collect();
 for(int j=2;j<argc;j++){int id=stoi(argv[j]);train(s,id,id%2,stoi(argv[1]));}
}
