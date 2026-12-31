#include "samples23.hpp"
namespace pool23{
constexpr int W=32,N=96;
struct Gram{
 double grad[N]{},teach[N]{},h[N][N]{},mass[G23]{},bias[G23]{},prev[G23]{},joint[G23][N]{};
 double n=0;
};
struct Block{
 alignas(64)float h[N][N]{};
 int n=0;
 void flush(Gram&r){
  if(!n)return;
  for(int i=0;i<N;i++)for(int j=0;j<=i;j++){r.h[i][j]+=h[i][j];h[i][j]=0;}
  n=0;
 }
 void add(Gram&r,const Sample&u,const int16_t (&z)[2][32]){
  alignas(64)float v[N];
  for(int i=0;i<W;i++){
   v[i]=u.f[i]*(1.f/32);
   v[W+i]=u.f[i]*z[0][i]*(1.f/65536);
   v[2*W+i]=u.f[i]*z[1][i]*(1.f/65536);
  }
  int q0=u.raw&1023,q=u.target,y=u.raw>>10;
  double p0=q0==512?.5:(q0+.5)/512;
  double p=q==512?.5:(q+.5)/512;
  double w=p*(1-p);
  double off=double(prior[q]-prior[q0])-double(u.fine)*355./(1<<21);
  double teacher=w*off,g=teacher+(y-p);
  int k=u.id;
  r.n++;r.mass[k]+=w;r.bias[k]+=g;r.prev[k]+=teacher;
  for(int i=0;i<N;i++){
   r.grad[i]+=v[i]*g;r.teach[i]+=v[i]*teacher;r.joint[k][i]+=v[i]*w;
   float scale=float(w*v[i]);const int end=(i+16)&~15;
   #pragma omp simd
   for(int j=0;j<end;j++)h[i][j]+=v[j]*scale;
  }
  if(++n>=2048)flush(r);
 }
};
struct Trace{
 int16_t z[2][32]{};int tmp[32]{},cursor=0;
 void post(const Sample&u){
  int err=(u.raw>>10)*1024-(u.target==512?512:2*u.target+1);
  for(int j=0;j<W;j++)tmp[j]+=(err*u.f[j]+128)>>8;
  if(++cursor<4)return;
  cursor=0;
  for(int k=0;k<2;k++)for(int j=0;j<W;j++){
   int a=z[k][j];int d=k?16:1024;
   z[k][j]=int16_t(clamp(a-((d*a+16384)>>15)+tmp[j],-32768,32767));
  }
  fill_n(tmp,W,0);
 }
};
void moments(const string&part){
 auto list=files(part);const int count=list.size();
 auto all=make_unique<Gram[]>(47);auto temp=make_unique<Gram[]>(94);
 vector<string>logs(count);
 double start=omp_get_wtime();
 #pragma omp parallel for schedule(static,1)num_threads(2)
 for(int i=0;i<count;i++){
  Source d(list[i],part);Forward eng;eng.init(d);
  auto b=make_unique<Block[]>(47);Trace hist[47];int last=0;size_t n=0;
  auto *out=temp.get()+47*omp_get_thread_num();
  auto dig=d.visit(eng,[&](Forward&z,const Event&e,const Side&,int fr,int q,int y){
   if(last!=fr){last=fr;fill_n(hist,47,Trace{});}
   if(z.writing)return;
   Sample a;a.set(z,e,q,y);int k=z.adapt.group(z.t);
   b[k].add(out[k],a,hist[k].z);hist[k].post(a);n++;
  });
  for(int j=0;j<47;j++)b[j].flush(out[j]);
  ostringstream s;s<<d.m.id<<','<<d.x.n<<','<<n<<','<<dig<<'\n';logs[i]=s.str();
  if(i%5==0)cerr<<part<<' '<<i<<" n "<<n<<" s "<<omp_get_wtime()-start<<endl;
 }
 static_assert(sizeof(Gram)==sizeof(double)*(2*N+N*N+3*G23+G23*N+1));
 vector<double>out(47*sizeof(Gram)/8);
 for(int i=0;i<47;i++){
  size_t n=sizeof(Gram)/8;
  vector<double>b(n);
  memcpy(out.data()+n*i,temp.get()+i,sizeof(Gram));memcpy(b.data(),temp.get()+i+47,sizeof(Gram));
  for(size_t j=0;j<n;j++)out[n*i+j]+=b[j];
 }
 string data="i,events,active,digest\n";for(auto&q:logs)data+=q;
 p5::save5("path23/work/"+part+".gram",out.data(),out.size()*sizeof(double));
 p5::save5("path23/tables/mom_"+part+".csv",data.data(),data.size());
}
}
int main(int argc,char**argv){setup();for(int i=1;i<argc;i++)pool23::moments(argv[i]);}
