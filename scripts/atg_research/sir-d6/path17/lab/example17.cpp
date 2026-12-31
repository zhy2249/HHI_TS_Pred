#include "driver17.hpp"
#include <cassert>
int main(){
 setup();
 using namespace forecast11;
 pack17::Pair p;p.prepare(".");
 auto &a=p.adapt;auto &s=a.memory[0];auto&k=a.data[0];
 __m256i x=_mm256_setzero_si256(),ctrl=_mm256_setr_epi16(32,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);
 __m256i leakage;
 auto b=k.expand(0,leakage);
 assert(_mm256_extract_epi16(b,0)==1536&&_mm256_extract_epi16(leakage,0)==1024);
 auto f=[&](int y){
  __m256i X;
  auto w=a.read(0,ctrl,x,X,0);
  int sum=sum11(w),d=clamp((sum+128)>>8,-4096,4096);
  int v=project11(255,d);
  a.pending=v;a.observe(0,y);return v;
 };
 for(int j=0;j<4;j++)assert(f(1)==255);
 assert(!a.count[0]&&s.trace[0].u[0]==256&&s.trace[1].u[0]==256&&s.beta.u[0]==768);
 for(int j=0;j<4;j++)assert(f(0)==257);
 assert(s.trace[0].u[0]==-8&&s.trace[1].u[0]==0&&s.beta.u[0]==-24);
 assert(f(1)==255);p.reset();
 assert(!a.count[0]&&s.beta.u[0]==0&&s.trace[0].u[0]==0&&s.trace[1].u[0]==0&&s.queue.u[0]==0);
 assert(sizeof(fix3::Bin)==28&&sizeof(fix3::Read)==8);
 assert(sizeof(p.adapt.memory)==47*128);
 int n=0;
 for(int j=0;j<47;j++)for(int l=0;l<2;l++){
  auto&d=a.data[j];auto gain=d.expand(l,leakage);
  alignas(32)int16_t w[16],r[16];
  _mm256_store_si256((__m256i*)w,gain);_mm256_store_si256((__m256i*)r,leakage);
  for(int i=0;i<16;i++){
   assert(w[i]==((d.packed[l][i]&15)<<((d.step>>(4*l))&15)));
   assert(r[i]==(1<<(d.packed[l][i]>>4)));n++;
  }
 }
 std::cout<<"Pair17 numeric example, pre-update order, reset and "<<n<<" coefficient pairs verified\n";
}
