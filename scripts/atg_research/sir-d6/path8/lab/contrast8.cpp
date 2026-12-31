#include "pairs8.hpp"
using namespace split8;
struct Map8{float k,l,m,n,v[4],interaction[4],raw[4];};
struct Family{Map8 f[3][4];};
struct One{
 double g=0,h=0;
 double value(double a)const{return a*g/(16+h);}
 void push(double a,double r,double u){
   g+=a*r;h+=a*a*u;
 }
};
struct Bucket{
 One c;One b[4],p[4],un[4],pu[4],cells[4];
};
constexpr int Modes=23;
struct Counter{double save=0,quad=0;int n=0,changed=0;};
struct Probe{
 vector<Family>*z=nullptr;
 Bucket bin[Roles]{};
 Counter charge0[Roles][Modes]{};
 int ticks[Modes]{};
 double steps[Modes]{},b[4],p[4],sign[4],us[4];int cell=0;
 void reset(){fill_n(bin,Roles,Bucket{});}
 void query(const Row&r){
  auto&u=bin[r.tag];auto&m=(*z)[r.tag];double slope=0,cyc=0,unw=0,naive=0;
  double a=0,c=0,x=0,y=0,d=0,cc=u.c.value(1.);
  for(int k=0;k<4;k++){
   auto index=[&](int j){
    auto&f=m.f[j][k];
    return ((r.value[int(f.k)]>>int(f.m))&1)*2+((r.value[int(f.l)]>>int(f.n))&1);
   };
   int i=index(0),j=index(1);
   auto&v=m.f[0][k];auto&w=m.f[1][k];
   b[k]=v.v[i];p[k]=w.v[j];
   sign[k]=v.k==v.l&&v.v[0]==v.v[3]?0:(i==3?1:-1);
   us[k]=w.k==w.l?0:((j==0||j==3)?1:-1);
   double xx=u.b[k].value(b[k]),yy=u.p[k].value(p[k]);
   slope+=xx;cyc+=yy;unw+=u.un[k].value(sign[k]);naive+=u.pu[k].value(us[k]);
   if(!k){
    auto&f=m.f[2][0];int slot=index(2);cell=j;
    a=f.raw[slot];c=f.interaction[slot];x=xx;y=yy;d=u.cells[j].value(1.);
   }
  }
  double sc[Modes]={a,c,a+c,cc,x,y,d,slope,cyc,unw,naive,slope+cyc,
     .5*slope,.5*cyc,.5*unw,.5*naive,.5*(slope+cyc),.25*slope,.25*cyc,.25*(slope+cyc),.5*(x+y),.5*(cc+slope),.5*(cc+slope+cyc)};
  for(int k=0;k<Modes;k++){
   steps[k]=clamp(sc[k],-1.55,1.55);
   ticks[k]=int(lround(steps[k]*(16./log(2.))));
  }
 }
 void charge(const Row&r,const Event&e,int q){
  for(int k=0;k<Modes;k++){
   auto&b=charge0[r.tag][k];int z=rmap(q,ticks[k]);b.save+=price[q][e.y]-price[z][e.y];b.n++;b.changed+=q!=z;
  }
 }
 void send(const Row&r){
  auto&u=bin[r.tag];double g=r.g/1024.,h=r.h/1048576.;
  u.c.push(1.,g,h);u.cells[cell].push(1.,g,h);
  for(int k=0;k<4;k++){
   u.b[k].push(b[k],g,h);u.p[k].push(p[k],g,h);
   u.un[k].push(sign[k],g,h);u.pu[k].push(us[k],g,h);
  }
  for(int k=0;k<Modes;k++)charge0[r.tag][k].quad+=(steps[k]*g-steps[k]*steps[k]*h/2)/log(2.);
 }
};
int main(){
 setup();auto spec=get7<Family>("path8/work/s8.bin",Roles);auto v=files("select");vector<string>out(v.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int j=0;j<int(v.size());j++){
  Probe p;p.z=&spec;visit(v[j],p);ostringstream l;l<<setprecision(16);
  for(int t=0;t<Roles;t++)for(int k=0;k<Modes;k++){
   auto&b=p.charge0[t][k];l<<v[j].id<<','<<t<<','<<k<<','<<b.n<<','<<b.changed<<','<<b.save<<','<<b.quad<<'\n';
  }
  out[j]=l.str();
 }
 ofstream f("path8/tables/contrast8.csv");f<<"i,task,id,n,changed,gain,second\n";for(auto&u:out)f<<u;
}
