#include "phase4.hpp"
using namespace marks;
constexpr int T=16;
const char*types[T]={"right","up","backdiag","frontdiag","axis2","square","cross","rect","far","xline","yline","line","triangle","close","tensor","wide"};
struct Bin{int n=0,hit=0;};
struct Tot{int n=0,hit=0;double gain=0;};
inline int tab(const Code&e,int response){
 return 128*e.inside()+64*e.inter()+16*min(3,abs(response)-1)+4*shape(e.a())+2*(e.plane()>0)+(e.x()+e.y()<=4);
}
using Bins=Bin[T][256];
static Bins fitted{};
static uint16_t rows[T][256]{};
static void analyze(const Meta&m,bool fit,ostream&output,Bins&bank){
 auto data=marks::load(m);Known h;Tot totals[T][2]{};
 for(auto&e:data){
  int ans[T]{};int diagA=0,diagB=0;
  auto S=[&](int x,int y){return sgn(h.fetch(e,x,y));};
  for(int a:{-1,1}){
   ans[0]+=S(a,0);ans[1]+=S(0,a);
   ans[2]+=S(a,a);ans[3]+=S(a,-a);ans[4]+=S(a*2,0)+S(0,a*2);
   for(int b:{-1,1}){
    int p=S(a,0)*S(0,b)*S(a,b);
    ans[5]+=p;ans[6]+=S(a,b)*S(-a,b)*S(0,2*b)+S(a,b)*S(a,-b)*S(2*a,0);
    ans[7]+=S(a,0)*S(0,2*b)*S(a,2*b)+S(2*a,0)*S(0,b)*S(2*a,b);
    ans[8]+=S(2*a,0)*S(0,2*b)*S(2*a,2*b);
    diagA+=S(a,0)*S(a,b)*S(2*a,b)+S(0,a)*S(b,a)*S(b,2*a);
    diagB+=S(a,b)*S(2*a,2*b)*S(3*a,3*b);
   }
   ans[9]+=S(a,0)*S(2*a,0)*S(3*a,0);ans[10]+=S(0,a)*S(0,2*a)*S(0,3*a);
  }
  ans[11]=ans[9]+ans[10]+diagB;
  ans[12]=diagA;
  ans[13]=ans[5]+diagA+ans[6];
  ans[14]=ans[5]+ans[7]+ans[8];ans[15]=ans[14]+ans[11]+diagA+ans[6];
  for(int i=0;i<T;i++)if(ans[i]){
   int k=tab(e,ans[i]);bool hit=(ans[i]<0)==e.sign();
   auto&b=bank[i][k];b.n++;b.hit+=hit;
   if(!fit){auto&z=totals[i][e.inside()];z.n++;z.hit+=hit;z.gain+=1-price[rows[i][k]][hit];}
  }
  h.put(e);
 }
 if(!fit)for(int i=0;i<T;i++)for(int j=0;j<2;j++){
  auto&z=totals[i][j];
  output<<m.id<<','<<types[i]<<','<<j<<','<<z.n<<','<<z.hit<<','<<z.gain<<'\n';
 }
}
void verify(const Meta&m,ostream&w){
 Input a(m);Extra e(m);auto bits=marks::load(m);int i=0,n=0,unit=0,n1=0;
 for(int k=0;k<int(a.n);k++){
  auto&z=e[k];if(a[k].role!=37||(z.line!=4160&&z.line!=4648))continue;
  assert(i<int(bits.size()));auto&c=bits[i];
  assert(c.sign()==a[k].y && (z.line==4160)==c.inside());n+=c.inside();
  if(!c.inside())assert(c.position()==z.val[1]&&c.count()==z.val[0]);
  if(!i||bits[i-1].tu!=c.tu){unit++;assert(c.first());}
  n1+=c.a()==1;
  assert(c.x()<c.w()&&c.y()<c.h()&&c.a()>0);
  i++;
 }
 assert(i==int(bits.size()));
 w<<m.id<<','<<i<<','<<n<<','<<unit<<','<<n1<<'\n';
}
int main(){
 setup();Bins testing{};vector<string>audit,results;
 for(string part:{"train","select"}){
  for(auto&m:files(part)){
   ostringstream v,w;w<<setprecision(15);verify(m,v);audit.push_back(v.str());
   analyze(m,part=="train",w,part=="train"?fitted:testing);if(part=="select")results.push_back(w.str());
  }
  if(part=="train"){
   ofstream w("path4/tables/plaquette_fit.csv");w<<"shape,k,n,hits,row\n";
   for(int i=0;i<T;i++)for(int j=0;j<256;j++){
    auto&b=fitted[i][j];double p=(b.hit+32.)/(b.n+64);
    rows[i][j]=b.n==0||abs(p-.5)<.002?512:clamp(int(p*512),0,511);
    if(b.n)w<<types[i]<<','<<j<<','<<b.n<<','<<b.hit<<','<<rows[i][j]<<'\n';
   }
  }
 }
 writeLines("phase_audit","i,n,inside,units,ones",audit);
 writeLines("loop","i,shape,inside,n,hit,gain",results);
}
