#include "path.hpp"
using namespace p5;
namespace spin {
struct Sample{int group=0,value=0;};
struct Rate{
 float g=0,h=0;
 void post(float feat,int u){g+=u*feat;h+=feat*feat;}
 float predict(float feat,float ridge)const{return feat*g/(h+ridge);}
};
constexpr int K=16;
const char*tag[K]={"binary","balanced","match","divide","product2","root","clip","strong","unit","principal","weighted","gate","score","smooth","only","confidence"};
constexpr int S=48,Type5=2;
struct Tracker{
 Sample v[136][136]{};
 int id=-1;
 Rate st[4][K]{};
 int num=0;float sum=0,mean=0;
 void clear(int tid){id=tid;for(auto&r:st)fill_n(r,K,Rate{});num=0;sum=0;mean=0;}
 int ask(const marks::Code&x,float*t){
  if(id!=int(x.tu))clear(x.tu);
  float energy=(sum+8.f)/(num+4.f);
  int mag=min(12,x.a()),k=0;
  int links[8],sg[8];float feature[8][K]{};

  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)if(i||j){
   auto u=v[4+x.y()+j][4+x.x()+i];if(u.group!=id)continue;
   int d=!i?0:!j?1:i==j?2:3;int a=abs(u.value);
   int s=marks::sgn(u.value);
   int aa=a*mag;
   float agree=2.f*aa/(a*a+mag*mag),w=sqrtf(float(min(a,4)*min(mag,4)));
   float gate=min(3.f,aa/energy);
   float z[]={1.f,agree,agree*w,4.f*aa/(a*a+mag*mag+2.f*energy),float(min(2,mag)*min(2,a)),w,float(min(4,aa)),.5f*(1+min(6,aa)),float(aa==1),
    min(4.f,.5f*(a+mag)),.5f*(1+gate),gate,sqrtf(gate),2*gate/(1.f+gate),float(aa>1),sqrtf(agree*gate)};
   int b=k++;links[b]=d;sg[b]=s;
   for(int l=0;l<K;l++){
    feature[b][l]=z[l];
    float lam=l==4||l==6||l==7||l==9?24.f:8.f;
    float vote=s*st[d][l].predict(z[l],lam);
    t[l]+=vote;
   }
  }
  int sign=1-2*x.sign();
  for(int b=0;b<k;b++)for(int l=0;l<K;l++)st[links[b]][l].post(feature[b][l],sign*sg[b]);
  auto&slot=v[4+x.y()][4+x.x()];assert(slot.group!=id);slot={id,sign*mag};num++;sum+=mag*mag;
  return k;
 }
};
struct Bin{int n=0;double g=0,h=0;float scale=0;};
struct Fit{Bin v[K][S]{};};
struct Result{int n=0;double gain=0;};
void run(const Meta&m,Fit&fit,bool update,string&out){
 Tracker b;auto code=marks::load(m);Result result[Type5][K][2]{};
 for(auto&x:code){
  float u[K]{};b.ask(x,u);
  for(int l=0;l<K;l++){
   float score=clamp(u[l],-2.f,2.f);
   int tag0=16*x.inside()+8*x.inter()+4*(x.a()>1)+2*(x.w()+x.h()>31)+(x.plane()>0);
   if(update)for(int j:{32+(tag0&3)+((tag0>>3)*4),tag0}){
    auto&v=fit.v[l][j];
    v.n++;v.g+=.5f*score*(1-2*x.sign());v.h+=.25*score*score;
   }else for(int j=0;j<Type5;j++){
    int key=j?tag0:32+(tag0&3)+((tag0>>3)*4);
    int i=clamp(int(round(-ticks*fit.v[l][key].scale*score)),-40,40);
    auto&r=result[j][l][x.inside()];r.n+=i!=0;r.gain+=1-price[table0[512][48+i]][x.sign()];
   }
  }
 }
 if(!update){
  ostringstream w;w<<setprecision(16);
  for(int c=0;c<Type5;c++)for(int l=0;l<K;l++)for(int t=0;t<2;t++){
   auto&r=result[c][l][t];w<<m.id<<','<<l+K*c<<','<<tag[l]<<c<<','<<6+t<<','<<r.n<<','<<r.gain<<'\n';
  }out=w.str();
 }
}
int main0(){
 setup();Fit global;
 for(string part:{"train","select"}){
  auto z=files(part);vector<Fit> fit(z.size());vector<string>lines(z.size());
  #pragma omp parallel for num_threads(2) schedule(dynamic)
  for(size_t i=0;i<z.size();i++)run(z[i],part=="train"?fit[i]:global,part=="train",lines[i]);
  if(part=="train"){
   ofstream out("path5/tables/spin_fit.csv");out<<"term,class,n,g,h,scale\n";
   for(int j=0;j<K;j++)for(int k=0;k<S;k++){
    auto&r=global.v[j][k];for(auto&f:fit){auto&u=f.v[j][k];r.n+=u.n;r.g+=u.g;r.h+=u.h;}
    r.scale=clamp(r.g/(r.h+8.),0.,3.);
    out<<j<<','<<k<<','<<r.n<<','<<r.g<<','<<r.h<<','<<r.scale<<'\n';
   }
  }else store5("spin","i,key,description,type,n,saved",lines);
 }
 return 0;
}
}
int main(){return spin::main0();}
