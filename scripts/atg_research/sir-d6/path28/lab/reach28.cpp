#include "dynamic28.hpp"
namespace quick28{
struct Packet{int16_t s,raw,q,id;int16_t obs[8];float h[16];};
struct Price{
 double head[24][24]{};
 double action[2][16][3][3]{};
 void add(Packet&v,const Params&param,double*future){
  double p=(v.q+.5)/512,t=p*(1-p);alignas(64)double x[24];
  for(int i=0;i<16;i++)x[i]=v.h[i];
  for(int i=0;i<8;i++)x[i+16]=v.obs[i]/64.;
  for(int i=0;i<24;i++){
   double z=t*x[i];
   #pragma omp simd
   for(int j=0;j<=i;j++)head[i][j]+=z*x[j];
  }
  int y=v.id&1;
  for(int i=0;i<16;i++){
   auto&h=action[y][i];double w=future[i],z=x[i],s=x[17];
   h[0][0]+=w*z*z;h[0][1]+=w*z;h[0][2]+=w*s*z;
   h[1][1]+=w;h[1][2]+=w*s;h[2][2]+=w*s*s;
   double a=param.a[y][i],r=param.r[i];future[i]=a*a*w+t*r*r;
  }
 }
};
void run(){
 Net net;ifstream src("path28/work/power_4.nn",ios::binary);
 src.read((char*)net.data(),sizeof net);assert(src&&src.peek()==EOF);
 auto ls=files("train");auto sums=make_unique<Price[]>(2*384);vector<string>out(ls.size());double start=omp_get_wtime();
 #pragma omp parallel for schedule(static,1)num_threads(2)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,"train");Reference v;v.init(d);vector<Packet>pending;
  auto p=sums.get()+384*omp_get_thread_num();
  alignas(64)float h[16]{};long n=0;int frame=-1;
  auto close=[&](){
   double f[16]{};
   for(int k=pending.size();k-->0;){
    auto&v=pending[k];int id=v.id/2;p[id].add(v,net[id],f);
   }
   pending.clear();fill_n(h,16,0);
  };
  auto hash=d.visit(v,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
   if(f!=frame){close();frame=f;}
   if(e.role==37)return;
   auto&t=pending.emplace_back();n++;
   t.s=u.amount;t.raw=e.u;t.q=q;t.id=(u.token&511)*2+y;
   Input x;x.set(e.u,u.amount,u.secondary,e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
   memcpy(t.obs,x.x,16);memcpy(t.h,h,64);
   auto&b=net[u.token&511];
   for(int j=0;j<16;j++)h[j]=std::clamp(b.a[y][j]*h[j]+(b.b[y][j]+b.k[y][j]*(t.s/64.f)),-24.f,24.f);
  });close();assert(n==m.n);
  out[i]=to_string(m.id)+","+to_string(hash)+","+to_string(n)+"\n";
  if(!(i%7))cerr<<m.id<<" "<<omp_get_wtime()-start<<endl;
 }
 vector<double>x(sizeof(Price)*384/8),y(x.size());memcpy(x.data(),sums.get(),x.size()*8);memcpy(y.data(),sums.get()+384,x.size()*8);
 for(size_t i=0;i<x.size();i++)x[i]+=y[i];
 p5::save5("path28/work/reach28.metric",x.data(),8*x.size());
 string msg="i,digest,n\n";for(auto&v:out)msg+=v;send28("reach",msg);
}
}
int main(){setup();quick28::run();}
