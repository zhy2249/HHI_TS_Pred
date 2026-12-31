#include "meter.hpp"
struct Dual{
 double g=0,w=0,d=0,r=0,t=0,avg=0;
 double correct(double x,int kind,double st)const{
  double u=kind==2?.5:1.,b=kind==2?.0:kind==0?1.0:1.5;
  double g0=g-u*avg*b;
  double den=(st+w)*(st+t)-d*d;
  return ((g0*(st+t)-r*d)+x*(r*(st+w)-g0*d))/den;
 }
 void push(double s,double x,double h,double v,double k){
  g+=s-k*g;avg+=v-k*avg;
  w+=h-k*w;r+=s*x-k*r;
  d+=x*h-k*d;t+=x*x*h-k*t;
 }
};
struct Spec2{const char*name;int feature,tps,mode,sh;double ridge,amp,share;};
constexpr Spec2 models[]={
 {"D-flat",0,0,0,10,24,.45,0},{"D-trend",1,0,0,10,24,.5,0},{"D-slope",2,0,0,10,24,.5,0},
 {"D-cavity",3,0,0,10,24,.5,0},{"D-raw",4,0,0,10,24,.5,0},{"D-boost",5,0,0,10,24,.5,0},
 {"D-rely",6,0,0,10,24,.5,0},{"D-room",7,0,0,10,24,.5,0},{"D-edge",8,0,0,10,24,.5,0},
 {"E-contrast",2,0,2,10,24,.75,0},{"E-code",3,0,2,10,24,.75,0},{"E-raw",4,0,2,10,24,.75,0},
 {"L-role",3,0,0,13,24,.5,0},{"L-family",3,1,0,13,24,.5,0},{"L-all",3,2,0,13,24,.5,0},
 {"L-signed",2,0,0,13,24,.5,0},{"L-both",3,0,0,13,24,.5,.25},
 {"L-dual",3,0,2,13,24,.67,.25},{"L-more",3,0,0,12,8,.5,.25},
 {"L-raw",4,0,0,12,24,.5,.25},{"L-linear",1,0,0,12,24,.5,.25},
 {"L-free",3,0,2,12,24,.75,0},{"L-cross",5,0,0,13,24,.5,.25}};
inline double arg(const Tick&e,double delta,double slope,double p,double q,int k){
 switch(k){
  case 0:return 0;
  case 1:return q>=p?1:-1;
  case 2:return 2*(q-p);
  case 3:return clamp(delta,-2.,2.);
  case 4:return 2*(p-.5);
  case 5:return clamp(slope,-2.,2.);
  case 6:return 2*(q-.5);
  case 7:return p<.5?-1:1;
  default:return clamp(delta-slope,-2.,2.);
 }
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 ifstream src("work/"+part+".txt");Meta m;
 ofstream out(string(dir6)+"dual_"+part+".csv");
 out<<setprecision(16)<<"i,key,role,n,reached,altered,extra,early,late\n";
 int j=0;
 while(m.next(src)){
  Timeline a(m);
  for(auto&p:models){
   Dual bank[39]{};struct Amount{int n=0,seen=0,sw=0;double early=0,late=0;};Amount s[38]{};
   double k=ldexp(1.,-p.sh);int age=0;
   for(int i=0;i<int(a.n);i++){
    auto&e=a[i];auto&x=s[e.role];x.n++;
    if(e.start&32){fill_n(bank,39,Dual{});age=0;}
    if(!active(e))continue;
    x.seen++;
    double u=prob(e.base),q=prob(e.flux),d=q-u,h=q*(1.-q),b=e.y-q;
    double y=arg(e,prior[e.flux]-prior[e.base],prior[e.flux]-prior[e.host],u,q,p.feature);
    int role=p.tps==2?0:p.tps==1?unit6(e.role):e.role;
    double theta=bank[role].correct(y,p.mode,p.ridge);
    if(p.share)theta+=(bank[38].correct(y,p.mode,p.ridge)-theta)*p.share;
    int row=quantrow(e.flux,theta*p.amp);
    (age<256?x.early:x.late)+=price[e.flux][e.y]-price[row][e.y];
    x.sw+=row!=e.flux;
    bank[role].push(b,y,h,d,k);
    if(p.share)bank[38].push(b,y,h,d,k);
    age++;
   }
   for(int r=0;r<38;r++){auto&z=s[r];out<<m.id<<','<<p.name<<','<<r<<','<<z.n<<','<<z.seen<<','<<z.sw<<','<<z.early+z.late<<','<<z.early<<','<<z.late<<'\n';}
  }
  if(++j%10==0)cerr<<j<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
