#pragma once
#include "stem25.hpp"
#include "events25.hpp"
namespace stem25{
constexpr int Wide=56;
struct Law25{
 int16_t w[2][64];int16_t slope,shift;
 int dot(int a,const Coordinates&c)const{
  int s=0;for(int i=0;i<Wide;i++)s+=c.z[i]*w[a][i];
  return (s+(1<<(shift-1)))>>shift;
 }
};
inline int generate(int u,int step){
 step=clamp(step,-96*256,96*256);int v=(step+128)>>8;
 int q=unit24::interval(u,v);
 return forecast11::project11(q,step-256*v);
}
struct Segment{
 int8_t x[Wide];
 uint8_t y,len;
 int16_t u[6];
};
struct Sequence{
 vector<Segment> records;
 vector<uint32_t> start;
 string tag;
};
struct Set{
 vector<Sequence> clips;
 void load(string part){
  auto ls=files(part);clips.resize(ls.size());
  #pragma omp parallel for schedule(dynamic) num_threads(2)
  for(int i=0;i<int(ls.size());i++){
   Source d(ls[i],part);Full p;p.init(d);Coordinates c;Sequence&out=clips[i];
   int old=-1;
   auto digest=d.visit(p,[&](Full&q,const Event&e,const Side&s,int f,int pred,int y){
    if(f!=old){out.start.push_back(out.records.size());old=f;}
    int k=substage(e,s);
    if(k<=0)return;
    if(k==1){c.fix(q,e.u,pred,s,!q.hist.ongoing);return;}
    if(k==2){
     auto&r=out.records.emplace_back();memcpy(r.x,c.z,Wide);r.y=r.len=0;
    }
    auto&r=out.records.back();
    assert(r.len==k-2&&r.y==((1u<<r.len)-1));r.u[r.len]=e.u;r.y|=y<<r.len;r.len++;
   });
   out.start.push_back(out.records.size());
   ostringstream z;z<<d.m.id<<','<<digest<<','<<out.records.size()<<'\n';out.tag=z.str();
  }
  string v="i,digest,n\n";for(auto&q:clips)v+=q.tag;
  store25("bank_"+part,v);
 }
};
struct Mem{
 double g[Wide*2]{},h[Wide*2][Wide*2]{};
 double b[6]{};
 void add(const double*x,double r,double w){
  for(int i=0;i<2*Wide;i++){
   g[i]+=x[i]*r;double d=w*x[i];
   #pragma omp simd
   for(int j=0;j<=i;j++)h[i][j]+=d*x[j];
  }
 }
};
void earn(const Set&a,const Law25&law,string tag,int method){
 auto p=make_unique<Mem[]>(2);
 #pragma omp parallel for schedule(static,1) num_threads(2)
 for(int i=0;i<int(a.clips.size());i++){
  auto&f=a.clips[i];auto&u=p[omp_get_thread_num()];
  double state[2][Wide]{};int k=0;
  for(int t=0;t<f.records.size();t++){
   while(t==f.start[k]){k++;memset(state,0,sizeof state);}
   const auto&z=f.records[t];int l=0,b=0;
   for(int j=0;j<Wide;j++){l+=z.x[j]*law.w[0][j];b+=z.x[j]*law.w[1][j];}
   l=(l+(1<<(law.shift-1)))>>law.shift;b=(b+(1<<(law.shift-1)))>>law.shift;
   double r=0,w=0;
   for(int j=0;j<z.len;j++){
    int q=generate(z.u[j],l+b*j+law.slope*fix3::scaleof(z.u[j]));double p0=(q+.5)/512.;
    int y=(z.y>>j)&1;
    double c=method==0?1.:method==1?(j==0?1.:0.):method==2?(j?1.:0.):(j-1.)*.5;
    r+=c*(y-p0);w+=c*c*p0*(1.-p0);
   }
   alignas(64)double v[Wide*2];
   for(int m=0;m<2;m++)for(int j=0;j<Wide;j++){
    double h=state[m][j],x=z.x[j]/32.;
    v[Wide*m+j]=h*x;
    state[m][j]=clamp(h*(m?2047./2048:31./32)+x*r/16.,-16.,16.);
   }
   u.add(v,r,w);u.b[0]++;u.b[1]+=r;u.b[2]+=r*r;u.b[3]+=w;u.b[4]+=z.len;
  }
 }
 vector<double>x(sizeof(Mem)/8),y(x.size());memcpy(x.data(),p.get(),sizeof(Mem));memcpy(y.data(),p.get()+1,sizeof(Mem));
 for(int j=0;j<int(x.size());j++)x[j]+=y[j];
 p5::save5("path25/work/"+tag+".moment",x.data(),x.size()*8);
}
}
