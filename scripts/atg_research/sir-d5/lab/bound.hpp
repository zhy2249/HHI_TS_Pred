#pragma once
#include <array>
#include <cmath>
#include <algorithm>
#include <vector>
namespace curve {
using V=std::array<double,3>;
struct Item{float base,a,b;int y;};
struct Hess{
 double g[3]{},A[3][3]{};
};
constexpr V lo={0,0,-.5},hi={1.5,1.5,.5};
double clamp0(double a,int k){return std::clamp(a,lo[k],hi[k]);}
struct Bound{
 double ceil0=1e100,best=-1e100,ref=0;V y{};int it=0;
};
double value(const std::vector<Item>&d,V p,Hess&out){
 double f=0;
 for(auto&e:d){
  const double v[3]={e.a,e.b,1.};
  double z=e.base+v[0]*p[0]+v[1]*p[1]+p[2];
  double a=std::exp(z),q=a/(1+a);
  f+=z*e.y-std::log1p(a);
  double h=q*(1-q),g=e.y-q;
  for(int j=0;j<3;j++){
   out.g[j]+=g*v[j];
   for(int t=0;t<3;t++)out.A[j][t]+=h*v[j]*v[t];
  }
 }
 return f/std::log(2.);
}
Bound calc(const std::vector<Item>&d){
 Bound answer;Hess blank;
 answer.ref=value(d,{},blank);
 V p{.58,.61,0};
 double last=-1e100;
 V u=p;
 for(int it=0;it<23;it++){
  Hess h;double f=value(d,p,h);
  answer.it++;
  double slack=0;
  for(int i=0;i<3;i++)slack+=h.g[i]*((h.g[i]>0?hi[i]:lo[i])-p[i]);
  double upper=f+slack/std::log(2.);
  answer.ceil0=std::min(answer.ceil0,upper);
  if(f>answer.best){answer.best=f;answer.y=p;}
  if(answer.ceil0-answer.best<std::max(.0002,1.e-9*d.size()))break;
  if(f<last-1.e-6){
   for(int a=0;a<3;a++)p[a]=(p[a]+u[a])*.5;
   continue;
  }
  u=p;last=f;
  for(int k=0;k<200;k++){
   for(int j=0;j<3;j++){
    double q=h.g[j];for(int t=0;t<3;t++)q-=h.A[j][t]*(p[t]-u[t]);
    p[j]=clamp0(p[j]+q/(h.A[j][j]+1.e-10),j);
   }
  }
 }
 if(answer.ceil0+1.e-5<answer.best)std::abort();
 return answer;
}
inline float logit(int row){return float(std::log((2*row+1.)/(1023.-2*row)));}
}

