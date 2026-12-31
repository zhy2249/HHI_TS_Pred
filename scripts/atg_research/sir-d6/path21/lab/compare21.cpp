#include "run21.hpp"
#include "run18.hpp"
#include "income21.hpp"
static double now21(){
 timespec z;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&z);return z.tv_sec+z.tv_nsec*1e-9;
}
struct Out21{Measure w;double time;size_t size;uint64_t state;};
template<class E>__attribute__((noinline)) Out21 test(const Study&d){
 E p;p.prepare(".");
 int frame=0;Measure m;uint64_t probe=0;
 double start=now21();
 auto dig=d.visit(p,[&](auto&u,const Event&e,const Side&,int f,int row,int y){
  if(f!=frame){if(frame)m.flush();frame=f;}m.post(row,y,frame==1,e.role==37);
  for(int i=0;i<16;i+=4){
   uint64_t a;memcpy(&a,u.state.h+i,8);probe=(probe<<11)|(probe>>53);probe^=a;
  }
 });
 double dt=now21()-start;m.flush();assert(m.digest==dig);
 return {m,1.e9*dt/d.x.n,sizeof p,probe};
}
void exact(){
 line21::Exact q;q.prepare(".");direct18::Wave p;p.prepare(".");
 int checked=0;
 for(int g=0;g<48;g++)for(int j=0;j<4;j++)for(int y=0;y<2;y++){
  auto w=q.net.update<3>(g,j*128,y,0);alignas(32) int16_t v[16];
  _mm256_store_si256((__m256i*)v,w);
  for(int k=0;k<16;k++){
   int a=nibble(p.net.code[g*8+2*j+y],k)-5;
   assert(a*2048==v[k]);checked++;
  }
 }
 cout<<checked<<" coefficient entries matched"<<endl;
}
int main(){
 setup();exact();
 using call=Out21(*)(const Study&);
 vector<call>tests={test<direct18::Wave>,test<line21::Exact>,test<line21::Soft>,test<line21::Direct>,test<line21::Both>,test<line21::Truth>,test<line21::Smooth>,test<line21::Old>,test<line21::First>};
 auto list=files("select");vector<string>out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Study d(m,"select");ostringstream t;t<<setprecision(17);Out21 saved{};
  for(size_t k=0;k<tests.size();k++){
   auto r=tests[k](d);auto&w=r.w;
   if(k==0)saved=r;
   if(k==1)assert(r.state==saved.state&&w.digest==saved.w.digest&&w.total==saved.w.total&&w.cost==saved.w.cost);
   t<<m.id<<','<<int(k)-1<<','<<w.digest<<','<<w.cost<<','<<w.total<<','<<w.first<<','<<w.ep<<','<<r.state<<','<<r.time<<','<<r.size<<'\n';
  }
  out[i]=t.str();cerr<<m.id<<endl;
 }
 string v="i,idx,hash,cost,payload,first,ep,state,ns,object\n";
 for(auto&u:out)v+=u;
 share21::save21("lines_raw",v);
}
