#include "tree.hpp"
using namespace ph4;
constexpr int K=12,S=16;
const char* names[K]={"sequential","delayed","history","top","tree","line","fused","sparse","batch","forest","pack","integer"};
struct Term{double g=0,h=0,n=0;float b=0;};
using Fit=array<array<Term,S>,K>;
struct Tot{int n=0,hit=0;double gain=0;};
void go(const Meta&m,Fit&f,bool fit,ostream&res){
 auto a=marks::load(m);Coherent short0,batch,rounding;Tot all[K][2]{};
 for(int st=0,end=0;st<int(a.size());st=end){
  auto&head=a[st];int n=min(head.count()-head.position(),16);
  assert(n>0);end=st+n;assert(end<=int(a.size())&&a[end-1].tu==head.tu);
  short0.start(head.tu);batch.start(head.tu);rounding.start(head.tu);
  for(int i=st;i<end;i++){
   auto&e=a[i];
   int x=e.x(),y=e.y(),pol=1-2*e.sign();
   auto j=short0.predict(x,y,i,8,st,false);
   auto w=batch.predict(x,y,i,8,st,false);
   auto u=rounding.predict(x,y,i,8,st,true);
   float pick=w.from<0?0:w.internal*(1-2*a[st+w.from].sign());
   float pickq=u.from<0?0:u.internal*(1-2*a[st+u.from].sign());
   float forest=abs(w.early)>=abs(pick)?w.early:pick;
   float hard=abs(u.early)>=abs(pickq)?u.early:pickq;
   float v[K]={j.all,w.all,w.early,w.highest,forest,pick,w.early+pick,
    abs(forest)<.18?0.f:forest,u.all,hard,abs(hard)<.125?0.f:hard,abs(hard)<.25?0.f:hard};
   for(int k=0;k<K;k++){
    if(!v[k])continue;
    int kind=e.inside()*8+4*e.inter()+2*int(e.a()>1)+int(e.w()+e.h()>=48);
    float q=clamp(v[k],-1.5f,1.5f);auto&b=f[k][kind];
    if(fit){b.n++;b.g+=.5f*pol*q;b.h+=.25*q*q;}
    else{
      int tick=clamp(int(roundf(-b.b*q*16.f/logf(2.f))),-36,36);
      auto&z=all[k][e.inside()];z.n+=tick!=0;z.hit+=tick!=0&&(tick>0)==e.sign();z.gain+=1.-price[table0[512][tick+48]][e.sign()];
    }
   }
   short0.after(x,y,i,pol);
   short0.put(x,y,i,pol);batch.put(x,y,i,pol);rounding.put(x,y,i,pol);
  }
  for(int i=st;i<end;i++){
   auto&e=a[i];int pol=1-2*e.sign();batch.after(e.x(),e.y(),i,pol);rounding.after(e.x(),e.y(),i,pol);
  }
 }
 if(!fit)for(int k=0;k<K;k++)for(int j=0;j<2;j++){
  auto&v=all[k][j];res<<m.id<<','<<names[k]<<','<<j<<','<<v.n<<','<<v.hit<<','<<v.gain<<'\n';
 }
}
int main(){
 setup();Fit fit{};
 for(string key:{"train","select"}){
  auto v=files(key);vector<Fit> stats(v.size());vector<string>out(v.size());
  #pragma omp parallel for num_threads(2) schedule(dynamic,1)
  for(int i=0;i<int(v.size());i++){
   ostringstream w;w<<setprecision(13);go(v[i],key=="train"?stats[i]:fit,key=="train",w);out[i]=w.str();
  }
  if(key=="train"){
   ofstream w("path4/tables/tree_fit.csv");w<<"shape,id,n,G,H,b\n";
   for(int k=0;k<K;k++)for(int c=0;c<S;c++){
    auto&z=fit[k][c];for(auto&h:stats){auto&q=h[k][c];z.g+=q.g;z.h+=q.h;z.n+=q.n;}
    z.b=clamp(z.g/(z.h+8),0.,3.);
    w<<names[k]<<','<<c<<','<<z.n<<','<<z.g<<','<<z.h<<','<<z.b<<'\n';
   }
  }else writeLines("tree","i,shape,inside,n,hit,gain",out);
 }
}
