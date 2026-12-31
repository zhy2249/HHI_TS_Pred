#include "network.hpp"
struct Acc {
 int n=0;
 double ref=0,old=0,b8=0,ideal=0,prices[9]{},cross=0,ss=0,sh=0,aa=0,bb=0,cc=0;
 void add(const Token&e,float s){
  const int y=e.y;bool bypass=e.role==37;n++;
  double p0=bypass?0:prior5[e.r],w0=bypass?0:prior5[e.w],p=1/(1+exp(-w0));
  ref+=bypass?1:paid(y,e.u);old+=bypass?1:paid(y,e.r);b8+=bypass?1:paid(y,e.w);
  s=clamp(s,-2.f,2.f);
  ideal+=log1p(exp((p0+s)*(1-2*y)))/log(2.);
  double z=s-w0+p0,t=w0-p0;
  cross+=z*(y-p);ss+=z*z*p*(1-p);sh+=z*t*p*(1-p);aa+=s*s*p*(1-p);bb+=s*(y-p);cc+=t*t*p*(1-p);
  for(int j=0;j<9;j++){
   double d=j<4?(.25*(j+1)*s):j<8?t+(.25*(j-3))*s:t+.5*z;
   int r=finalrow(e.r,d);
   prices[j]+=(bypass&&r==256?1:paid(y,r));
  }
 }
};
int main(int argc,char**argv){
 setup5();int id=stoi(argv[1]);
 for(int j=2;j<argc;j++){
  string name=argv[j];Engine m;m.load(name);
  ofstream out("tables/"+name+"_pre"+argv[1]+".csv");
  out<<setprecision(16)<<"id,role,n,ref,old,b8,ideal,p25,p50,p75,p100,add25,add50,add75,add100,blend,delta,var,proj,energy,grad,norm\n";
  for(auto&s:panel)if(s.title==id){
   Acc z[38];Buffer b("work/"+s.key+".tok");
   for(auto[i,n]:b.spans){
    m.clear();Cell cell;
    for(int a=i;a<i+n;a++){
     const auto&e=b.p[a];float d=m.predict(e,cell);assert(abs(d)<100);m.commit(e,cell);z[e.role].add(e,d);
    }
   }
   for(int k=0;k<38;k++){
    auto&v=z[k];
    out<<s.id<<','<<k<<','<<v.n<<','<<v.ref<<','<<v.old<<','<<v.b8<<','<<v.ideal;
    for(auto u:v.prices)out<<','<<u;
    out<<','<<v.cross<<','<<v.ss<<','<<v.sh<<','<<v.aa<<','<<v.bb<<','<<v.cc<<'\n';
   }
  }
  cerr<<name<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
