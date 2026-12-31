#include "units.hpp"
constexpr int speeds[]={2,5,8};
struct Column{double y=0,host=0,extra=0,level=0;};
struct Row{
 Column c[3];
 void advance(double res,double d0,double d1,double level){
  for(int i=0;i<3;i++){
   double r=ldexp(1.,-speeds[i]);auto&v=c[i];
   v.y+=r*(res-v.y);v.host+=r*(d0-v.host);v.extra+=r*(d1-v.extra);v.level+=r*(level-v.level);
  }
 }
};
struct Tot{
 double g=0,h=0,v=0,plus=0,minus=0;
 void mark(double x,double diff,double curve){
  x=clamp(x,-1.,1.);double t=x*diff;g+=t;h+=curve*x*x;v+=t*t;
 }
};
struct Audit{Tot values[3][3][4]{};int n=0;};
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 ifstream src("work/"+part+".txt");Meta m;
 ofstream res(string(dir6)+"bands_"+part+".csv");res<<setprecision(16)<<"i,role,scope,memory,source,n,g,h,v\n";
 int q0=0;
 while(m.next(src)){
  Timeline a(m);vector<Row>bank(Events+38+1);array<Audit,38>sums{};
  for(int j=0;j<int(a.n);j++){
   auto&e=a[j];if(e.start&32)fill(bank.begin(),bank.end(),Row{});
   if(e.c==1363+ep_site(4648)||e.c==1363+ep_site(4160))continue;
   double p=prob(e.base),q=prob(e.host),h=prob(e.flux),v=h*(1-h),u=e.y-h;
   auto&t=sums[e.role];t.n++;
   int idx[]={e.c,Events+e.role,Events+38};
   for(int group=0;group<3;group++){
    auto&r=bank[idx[group]];
    for(int i=0;i<3;i++){
     auto&v0=r.c[i];double den=max(.02,v0.level)+ldexp(.5,-speeds[i]);auto*rows=t.values[group][i];
     rows[0].mark(v0.y/den,u,v);
     rows[1].mark(-v0.host/den,u,v);
     rows[2].mark(-v0.extra/den,u,v);
     rows[3].mark(-(v0.host+v0.extra)/den,u,v);
    }
    r.advance(u,q-p,h-q,v);
   }
  }
  for(int l=0;l<38;l++)for(int g=0;g<3;g++)for(int k=0;k<3;k++)for(int j=0;j<4;j++){
   auto&r=sums[l];auto&t=r.values[g][k][j];
   res<<m.id<<','<<l<<','<<g<<','<<(1<<speeds[k])<<','<<j<<','<<r.n<<','<<t.g<<','<<t.h<<','<<t.v<<'\n';
  }
  if(++q0%10==0)cerr<<m.id<<' '<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
