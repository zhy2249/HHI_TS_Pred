#include "phase4.hpp"
using namespace marks;
struct Pair{int s=0,n=0,kind=0;};
constexpr int K=14;
const char*labels[K]={"D1","D2","D3","D4","D6","D8","soft","late","strong","reflect","mirror","m4","short","linked"};
struct Whole{int n=0,hit=0;double d=0;};
constexpr int Width=17,M=Width*Width;
struct Local{
 Pair link[M]{},light[M]{},all[M]{};
 Known old;
 int ti=0,step=0;
 static int dir(int x,int y){return y*Width+x;}
 void query(const Code&c,float*val){
  if(ti!=int(c.tu))ti=c.tu,step=0;
  int group=c.tu;step++;
  auto lookup=[&](Pair*p,int k){return p[k].kind==group?p[k]:Pair{};};
  int a=c.x(),b=c.y();
  int at=0,ind[2*M];float v[2*M];
  float sums[9]{},weight=0,mirror=0,shell=0,short0=0;
  auto add=[&](int i,int j,int t){
   int k=(j<0||(!j&&i<0))?dir(-i,-j):dir(i,j);
   int pos=dir(abs(i),abs(j));
   auto L=lookup(link,k),Q=lookup(light,k),A=lookup(all,pos);
   float sign=sgn(t),v0=L.s/(L.n+8.f);
   int r=max(abs(i),abs(j));sums[r]+=sign*v0;
   float x1=A.s/(A.n+16.f);
   weight+=x1*sign;if(r<=4)shell+=x1*sign;
   if(r<=3)short0+=L.s*sign/(L.n+4.f);
   val[6]+=L.s*sign/(L.n+24.f);
   val[7]+=L.s*sign/(L.n+2.f);
   val[8]+=Q.s*sign*min(abs(t),3)/(Q.n+24.f);
   if(a+c.x()+i<=8){
    auto Z=lookup(all,dir(a+c.x()+i,abs(j)));
    mirror+=sign*Z.s/(Z.n+16.f);
   }
   if(b+c.y()+j<=8){
    auto Z=lookup(all,dir(abs(i),b+c.y()+j));
    mirror+=sign*Z.s/(Z.n+16.f);
   }
   ind[at]=k;v[at++]=t;
  };
  for(int j=max(-8,-b);j<=min(8,c.h()-1-b);j++)
   for(int i=max(-8,-a);i<=min(8,c.w()-1-a);i++){
    int t=old.fetch(c,i,j);if(t)add(i,j,t);
   }
  float factor=1.f/sqrtf(1.f+.03f*at),s=0;
  int o=0;
  for(int r=1;r<=8;r++){s+=sums[r];if(r!=5&&r!=7)val[o++]=s;}
  val[9]=weight;val[10]=weight+mirror;val[11]=shell;val[12]=short0;val[13]=s*factor;
  // Commit all new pairs after predicting. Tie reflected axes as a separate model.
  auto put=[&](Pair*p,int id,int v,int n){
   auto&k=p[id];if(k.kind!=group){k.kind=group;k.s=k.n=0;}
   k.s+=v;k.n+=n;
  };
  for(int l=0;l<at;l++){
   int k=ind[l],dy=(k+8)/17,dx=abs(k-17*dy);int prod=sgn(int(v[l]))*(1-2*c.sign());
   int w=min(3,abs(int(v[l])))*min(c.a(),3);
   put(link,k,prod,1);put(light,k,prod*w,w);
   put(all,dir(dx,dy),prod,1);
  }
  old.put(c);
 }
};
const int S=32;
int group(const Code&v){return 16*v.inside()+8*v.inter()+4*(v.a()>1)+2*(v.plane()>0)+int(v.w()+v.h()>31);}
struct Bucket{double g=0,h=0;int n=0;float slope=0;};
using Matrix=array<array<Bucket,S>,K>;
void analyze(const Meta&m,bool fit,ostream&output,Matrix&bank){
 auto data=marks::load(m);Local h;Whole totals[K][2]{};
 for(auto&e:data){
  float v[K]{};h.query(e,v);
  int q=group(e);
  for(int i=0;i<K;i++)if(v[i]!=0.f){
   auto&b=bank[i][q];float z=clamp(v[i],-3.f,3.f);
   if(fit){b.n++;b.g+=z*(.5f-e.sign());b.h+=.25f*z*z;}
   else{
    auto&r=totals[i][e.inside()];r.n++;r.hit+=(z<0)==e.sign();
    int t=clamp(int(roundf(-z*b.slope*16.f/logf(2.f))),-36,36);
    r.d+=1-price[table0[512][48+t]][e.sign()];
   }
  }
 }
 if(!fit)for(int i=0;i<K;i++)for(int j=0;j<2;j++){
  auto&r=totals[i][j];output<<m.id<<','<<labels[i]<<','<<j<<','<<r.n<<','<<r.hit<<','<<r.d<<'\n';
 }
}
int main(){
 setup();Matrix merge{};
 for(string part:{"train","select"}){
  auto z=files(part);vector<string>out(z.size());vector<Matrix>all(z.size());
  #pragma omp parallel for num_threads(3) schedule(dynamic)
  for(int i=0;i<int(z.size());i++){
   ostringstream w;w<<setprecision(16);analyze(z[i],part=="train",w,part=="train"?all[i]:merge);
   out[i]=w.str();
  }
  if(part=="train"){
   ofstream f("path4/tables/correlate_fit.csv");f<<"shape,group,n,G,H,slope\n";
   for(int k=0;k<K;k++)for(int s=0;s<S;s++){
    auto&a=merge[k][s];for(auto&b:all){a.n+=b[k][s].n;a.g+=b[k][s].g;a.h+=b[k][s].h;}
    a.slope=clamp(a.g/(a.h+16.),-2.,2.);
    f<<labels[k]<<','<<s<<','<<a.n<<','<<a.g<<','<<a.h<<','<<a.slope<<'\n';
   }
  }
  else writeLines("correlate","i,shape,inside,n,hit,gain",out);
 }
}
