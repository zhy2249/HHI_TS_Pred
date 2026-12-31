#include "signals17.hpp"
using namespace studio17;
struct Range17{
 int v=510;long long b=0,total=0;double cost=0,first=0,ep=0;uint64_t hash=0;
 void flush(){total+=(b+16)/8*8;b=0;v=510;}
 inline void add(int q,int y,bool init,bool bypass){
  hash=hash*11400714819323198485ULL+q;double x=price[q][y];
  cost+=x;if(init)first+=x;if(bypass)ep+=x;
  if(q==512){b++;return;}
  int l=1+((v*min(q,511-q))>>9);int k;
  if((q>>8)==y){v-=l;k=v<256;}else{v=l;k=min(6,8-(31-__builtin_clz(unsigned(v))));}
  b+=k;v<<=k;
 }
};
struct Slot17{int16_t ix[16],coef[2][16];};
struct Plan17{
 Slot17 sites[49];
};
struct Tune17{
 Range17 meter;
 int16_t beta[49][16]{};
 inline int get(const Slot17&s,int t,const int16_t*f,const Stack17&h){
  int16_t*w=beta[t];
  if(!h.age){
   for(int i=0;i<16;i++){
    int j=s.ix[i];
    int v=(s.coef[0][i]*h.h[0][j]+s.coef[1][i]*h.h[1][j]+256)>>9;
    w[i]=int16_t(clamp(v,-32768,32767));
   }
  }
  int a=0;for(int i=0;i<16;i++)a+=w[i]*f[s.ix[i]];
  return a;
 }
};
template<int F,bool Adjust>void run(string code){
 auto list=files("select");
 ifstream in("path17/work/trial_"+code+".int",ios::binary|ios::ate);size_t bytes=in.tellg();
 assert(in&&bytes>0&&!(bytes%sizeof(Plan17)));in.seekg(0);
 vector<Plan17>plan(bytes/sizeof(Plan17));in.read((char*)plan.data(),bytes);assert(in);
 vector<string>out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  Study d(list[i],"select");Stack17 hist[49]{};
  explore17::Arc<true,F>p;p.prepare(".");
  int frame=0;vector<Tune17>m(plan.size());Range17 none;
  auto digest=d.visit(p,[&](auto&u,const Event&e,const Side&s,int n,int q,int y){
   if(frame!=n){
    if(frame){none.flush();for(auto&z:m)z.meter.flush();}
    std::fill_n(hist,49,Stack17{});frame=n;
   }
   bool ep=e.role==37;none.add(q,y,n==1,ep);
   if(u.writing){for(auto&z:m)z.meter.add(q,y,n==1,ep);return;}
   int16_t f[W];features(u,e,f);
   int t=u.t;auto&h=hist[t];
   for(int k=0;k<int(m.size());k++){
    auto&z=m[k];int move=z.get(plan[k].sites[t],t,f,h);
    int value=clamp(((move+u.predict+128)>>8)+((u.residue+32)>>6),-4096,4096);
    int pred=forecast11::project11(u.record,value);z.meter.add(pred,y,n==1,ep);
   }
   int ref=Adjust?q:u.record;
   h.advance(f,1024*y-(ref==512?512:2*ref+1));
  });
  ostringstream r;r<<setprecision(16);
  auto emit=[&](int k,Range17&v){
   v.flush();r<<d.m.id<<','<<code<<','<<k<<','<<v.cost<<','<<v.ep<<','<<v.first<<','<<v.total<<','<<v.hash<<'\n';
  };
  assert(none.hash==digest);emit(-1,none);
  for(int k=0;k<int(m.size());k++)emit(k,m[k].meter);out[i]=r.str();
 }
 string data="i,code,num,cost,ep,first,payload,hash\n";for(auto&v:out)data+=v;
 save17("check_"+code,data);cerr<<code<<" "<<plan.size()<<endl;
}
int main(int argc,char**argv){
 setup();
 for(int i=1;i<argc;i++){string x=argv[i];
  #define R(n,a) if(x==string(#n)+(a?"a":"r")){run<n,a>(x);continue;}
  R(17,0) R(17,1) R(16,0) R(16,1) R(19,0) R(19,1) R(21,1) R(23,1)
  abort();
 }
}
