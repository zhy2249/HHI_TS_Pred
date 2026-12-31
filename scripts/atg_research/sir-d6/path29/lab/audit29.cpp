#include "pace29.hpp"
#include "merge29.hpp"
namespace audit29 {
using namespace pace;
double eval(const pace::View&v,const pace::Gain&law,int which,double bump){
 double s[16]{},s0=0;
 for(int i=0;i<v.n;i++){
  auto&p=v.p[i];double score=p.l;
  int16_t x[16];auto u=p.x<0>();memcpy(x,&u,16);memcpy(x+8,p.h,16);
  for(int j=0;j<16;j++)score+=x[j]*s[j]/64.;
  assert(abs(score)<18);
  double error=p.bit-1/(1+exp(-score));
  s0-=log1p(exp(p.bit?-score:score));
  for(int j=0;j<16;j++){
   double a=law.decay.x[j]+(which==j?bump:0),k=law.learn.x[j]+(which==16+j?bump:0);
   s[j]=clamp(a*s[j]+k*x[j]*error/64.,-1.38625,1.38625);
  }
 }
 return s0;
}
void derivatives(){
 auto list=files("train");pace::Stream stream;stream.populate(list[0]);pace::Workspace work;
 pace::Gain target[37];ifstream f(dir+"R0e12.real",ios::binary);f.read((char*)target,sizeof target);assert(f);
 ostringstream o;o<<setprecision(15)<<"stream,role,num,param,numerical,analytic,absolute,scaled\n";
 for(int lab:{0,10,13,31}){
  auto&s=stream.token[lab];assert(!s.empty());auto v=s.front();v.n=min(v.n,1024);
  pace::Delta derivative{};fit(v,target[lab],derivative,work,true);auto&z=derivative.g;
  for(int j=0;j<32;j++){
   const double step=1.e-7;
   double d=(eval(v,target[lab],j,step)-eval(v,target[lab],j,-step))/(2*step);
   double g=j<16?z.decay.x[j]:z.learn.x[j-16];double delta=abs(g-d);
   o<<list[0].id<<','<<lab<<','<<v.n<<','<<j<<','<<d<<','<<g<<','<<delta<<','<<delta/max(1.,abs(d))<<'\n';
  }
 }
 const auto data=o.str();p5::save5("path29/tables/derivatives.csv",data.data(),data.size());
}
void example(){
 auto m=files("select").at(0);using Law=compact29::Forecaster<1,6,false>;Law h;Law::Rates rate[37]{};h.reset();
 pace::Plan p[37];ifstream in(dir+"R1e12.act",ios::binary);in.read((char*)p,sizeof p);assert(in);for(int i=0;i<37;i++)memcpy(rate[i].k,p[i].sensitivity,16);
 int n=0,count=0;uint64_t dig=0;ostringstream o,l;
 o<<"stream,frame,ordinal,context,group,raw,s,c,score,change,new_score,old,row,truth,error,visits,digest\n";
 l<<"lane,x,w,h,r,gain,before,add,direction,w0,w1,after\n";
 bool got=false;int tick[37]{};
 visit(m,"select",[&](const Event&e,const pace::Point*t,int sc,int old,bool reset){
  if(reset){h.reset();fill_n(tick,37,0);}
  if(!t){dig=dig*11400714819323198485ULL+old;n++;return;}
  int role=e.role;auto&slot=lite.get(e.c);Law::Temporary z;auto pre=h.live[role];
  int q=h.predict(z,role,rate[role],slot,e.u,t->s,t->c,e.extra.quality,e.lw,e.lh,e.depth);h.commit(z,role,slot,e.y,t->s);
  dig=dig*11400714819323198485ULL+q;
  if(!got&&abs(q-old)>=3&&role==31&&tick[role]>5){
   int16_t x[8],b[8],a[8];auto u=t->x<0>();memcpy(x,&u,16);memcpy(b,pre.d,16);memcpy(a,h.live[role].d,16);
   int ds=0;
   for(int j=0;j<8;j++){
    int delta=(b[j]+2)>>2;ds+=delta*x[j];
    int k=rate[role].k[0][j];int g=(k*x[j]+1024)>>11;int e0=(g*(-2*q-1)+512)>>10,e1=e0+g;
    l<<j<<','<<x[j]<<','<<int(slot.correction[j])<<','<<t->h[j]<<','<<int(slot.w[j])<<','<<k<<','<<b[j]<<','<<delta<<','<<g<<','<<e0<<','<<e1<<','<<a[j]<<'\n';
    assert(a[j]==clamp(b[j]+(e.y?e1:e0),-32768,32767));
   }
   int change=(ds+32)>>6;
   o<<m.id<<','<<int(e.seq)<<','<<n<<','<<e.c<<','<<role<<','<<e.u<<','<<t->s<<','<<t->c<<','<<sc<<','<<change<<','<<sc+change<<','<<old<<','<<q<<','<<int(e.y)<<','<<1024*e.y-2*q-1<<','<<tick[role]<<',';
   assert(q==step28::row(e.u,sc+change));got=true;
  }
  n++;tick[role]++;
 });
 assert(got);o<<dig<<'\n';
 auto x=o.str(),y=l.str();p5::save5("path29/tables/example.csv",x.data(),x.size());p5::save5("path29/tables/lanes.csv",y.data(),y.size());
}
}
int main(){setup();pull29::load();audit29::derivatives();audit29::example();}
