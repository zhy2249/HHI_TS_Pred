#pragma once
#include "label28.hpp"
#include "joint29.hpp"
#include "wire30.hpp"
#include "axis34.hpp"
namespace reach34 {
using namespace quick28;
using axis34::Keys;
struct Curve{
 axis34::Prefix history;
 Keys features{};int waiting=-1,opens=0,tu=0;
 void before(const Event&e,const Side&s){
  if(s.flag&40){assert(waiting==-1);history={};tu++;}
  if(which(e)<0){assert(waiting<0);return;}
  auto*a=s.val;int k=a[12];
  assert(k<=7);
  if(waiting<0){features.make(a,e.plane,e.mode,e.extra.quality,e.u,history);opens++;}
  else assert(k==waiting);
 }
 void commit(const Event&e,const Side&s,int y){
  if(which(e)<0)return;
  auto*t=s.val;int k=t[12];
  if(y&&k<7){waiting=k+1;return;}
  history.add(k+y,t[2],t[3]);waiting=-1;
 }
};
struct alignas(32) Weight {
 double y,z,h,n;
 inline void add(double a,double b,double c){y+=a;z+=b;h+=c;n++;}
};
template<class Fn>void evaluate(const string&part,const string&tag,Fn fn){
 auto ls=files(part);double t=omp_get_wtime();vector<string>out(ls.size());
 #pragma omp parallel for num_threads(2)schedule(static,1)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,part);Reference u;u.init(d);
  united30::Wrapper<4,4,0>p;p.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
  int prev=-1,n=0;Measure me;Curve curve{};
  auto dig=d.visit(u,[&](Reference&r,const Event&e,const Side&s,int f,int c,int y){
   if(f!=prev){if(prev>=0)me.flush();p.reset();prev=f;}
   p.amount=r.amount;p.secondary=r.secondary;
   int b=p.query(e,s);p.commit(y);me.post(b,y,f==1,e.role==37);
   curve.before(e,s);
   if(which(e)>=0){
    double v=prior27(b);n++;fn(m,j,curve.features,int(s.val[12]),y-v,prior27(c)-v,v*(1-v));
   }
   curve.commit(e,s,y);
  });
  me.flush();assert(curve.waiting==-1);
  ostringstream o;o<<m.id<<','<<dig<<','<<me.digest<<','<<me.total<<','<<n<<','<<curve.opens<<','<<curve.tu<<'\n';out[j]=o.str();
  if(j%15==0)cerr<<part<<' '<<j<<' '<<omp_get_wtime()-t<<endl;
 }
 string txt="i,teacher,slim,bits,n,paths,reset\n";for(auto&v:out)txt+=v;p5::save5("path34/tables/"+tag+"_"+part+".csv",txt.data(),txt.size());
}
}
