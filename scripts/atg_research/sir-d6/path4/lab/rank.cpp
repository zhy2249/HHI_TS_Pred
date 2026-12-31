#include "address4.hpp"
using namespace a4x;
struct Packet{
 U x[Dim],seq,len,ys;
 uint16_t q[8];
};
struct Candidate{int probe,b,axis;};
vector<Candidate> menus[Tasks];
vector<Packet>data4[Tasks];
struct Report{double g=0,h=0;};
int main(){
 setup();
 vector<Meta> tasks=files("train");int j=0;
 ofstream log("path4/tables/tune.csv");log<<"i,task,id,layout,shift,n,estimate\n"<<setprecision(14);
 for(int q=0;q<Tasks;q++){
  for(int h=0;h<Dim;h++){
   if(q==48&&h!=10&&h!=7&&h!=6&&h!=8&&h!=9&&h!=2&&h!=3&&h!=21&&h!=13)continue;
   for(int z=0;z<7;z++){
    if((h==21)!=(z==0))continue;
    menus[q].push_back({h,11,z});
   }
  }
 }
 for(auto&m:tasks){
  Data4 a(m);
  for(auto&v:data4)v.clear();
  for(int i=0;i<int(a.raw.n);i++){
   auto&e=a.raw[i];auto&s=a.side[i];Atom v{};v.set(e,s);if(v.pass())continue;
   int u=region(v);auto&vec=data4[u];
   if(u!=48||start(e,s)){
    vec.emplace_back();auto&r=vec.back();r.seq=e.seq;
    for(int j=0;j<Dim;j++){int k=value(v,j);assert(k>=0&&k<64);r.x[j]=k;}
   }
   assert(!vec.empty());
   auto&r=vec.back();assert(r.len<8);r.q[r.len]=a.pr[i];r.ys|=e.y<<r.len;r.len++;
  }
  string rows[Tasks];
  #pragma omp parallel for num_threads(3) schedule(dynamic)
  for(int u=0;u<Tasks;u++){
   auto&vec=data4[u];
   if(!vec.size())continue;
   struct Basis{float h,g;};
   vector<Basis> b(vec.size());
   for(size_t i=0;i<vec.size();i++){
    auto&x=vec[i];double v=0,s=0;
    for(int c=0;c<x.len;c++){
     float p=prob4(x.q[c]);s+=((x.ys>>c)&1)-p;v+=p*(1.f-p);
    }
    b[i]={float(v),float(s)};
   }
   ostringstream w;w<<setprecision(14);
   for(auto&spec:menus[u]){
    float state[64]{};
    int frame=-1;double g=0,h=0;
    for(size_t i=0;i<vec.size();i++){
     auto&r=vec[i];if(frame!=r.seq){frame=r.seq;fill_n(state,64,0.f);}
     int k=key4(r.x[spec.probe],spec.axis);
     float a=state[k];float y=b[i].g,v=b[i].h;
     g+=a*y;h+=a*a*v;
     state[k]=a+y-a/512.f;
    }
    for(int s:{10,11,12,13}){
     double scale=256./(1<<s)*std::log(2.)/16;
     double profit=scale*(g-.5*h*scale)/std::log(2.);
     w<<m.id<<','<<u<<','<<spec.probe<<','<<spec.axis<<','<<s<<','<<vec.size()<<','<<profit<<'\n';
    }
   }
   rows[u]=w.str();
  }
  for(auto&s:rows){log<<s;}log.flush();
  if(++j%10==0)cerr<<j<<'\n';
 }
}
