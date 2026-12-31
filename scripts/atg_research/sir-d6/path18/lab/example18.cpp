#include "run18.hpp"
using namespace direct18;
inline int piece18(const U*data,int i){return (data[i/2]>>(4*(i%2)))&15;}
int product18(int a,int b){
 int v=a*b+16384;return v>=0?v/32768:-int((-v+32767)/32768);
}
template<class Model>void test18(const string&name){
 Model p;p.prepare(".");int cases=0;
 for(int row=0;row<384;row++){
  auto&item=p.net.records[row];
  alignas(16)int16_t control[8];_mm_store_si128((__m128i*)control,item.weights());
  for(int i=0;i<8;i++)assert(control[i]==piece18(item.control,i)-7);
  for(int y=0;y<2;y++)for(int probe=0;probe<12;probe++){
   int drive=probe==0?64:probe==1?-128:probe==2?128:probe*23-132;
   assert(abs(drive)<=128);
   Atom f{};f.r=(probe%4)*128+27;f.group=row%48;
   alignas(32)int16_t start[16],b[16];State a{};
   for(int i=0;i<16;i++){
    start[i]=a.h[i]=probe==0?160:probe==1?16128:probe==2?-16128:(row*251+i*997+probe*827)%32257-16128;
    b[i]=probe==0?-80:probe==1?-6001:probe==2?6001:(row*437+i*129+probe*313)%16177-8088;
   }
   p.net.template write<3>(a,f,_mm256_load_si256((const __m256i*)b),y,drive,row);
   int table=(p.net.palette[row]>>(4*y))&15;
   for(int i=0;i<16;i++){
    int idx=piece18(p.net.event[row*2+y],i);
    int offset=int8_t(p.net.lut[table][0][idx]);int retain=p.net.lut[table][1][idx];
    int k=piece18(p.net.code[8*f.group+2*(f.r>>7)+y],i)-5;
    int move=13*(piece18(p.net.drift[f.group*2+y],i)-8);
    int x=clamp(int(b[i]),-6000,6000);
    int delta=product18(x*4,k*2048);int bias=product18(move*64,drive*64);
    int u=clamp(offset*8-delta+bias,-16128,16128);
    int z=u+product18(retain*128,start[i]-u);
    if(!row&&i==0&&probe==0)cout<<name<<" y "<<y<<" class "<<table<<" index "<<idx<<" center "<<offset<<" memory "<<retain<<" k "<<k<<" motion "<<move<<" u "<<u<<" new "<<z<<"\n";
    assert(a.h[i]==z);cases++;
   }
  }
 }
 for(int i=0;i<128;i++){p.adapt.pending=i*3;p.adapt.features=_mm256_set1_epi16(23);p.adapt.observe(2,i&1);}
 p.filter.v[1]=4;p.state.h[2]=4;
 p.reset();assert(!p.filter.v[1]&&!p.state.h[2]);
 for(int j=0;j<47;j++){
  assert(!p.adapt.count[j]);
  for(auto x:p.adapt.memory[j].beta.u)assert(!x);
  for(auto &t:p.adapt.memory[j].trace)for(auto z:t.u)assert(!z);
 }
 cout<<name<<" checks "<<cases<<" object "<<sizeof p<<" bytes\n";
}
int main(){setup();test18<Wave>("Wave18");test18<Byte>("Byte18");test18<Swift>("Swift18");}
