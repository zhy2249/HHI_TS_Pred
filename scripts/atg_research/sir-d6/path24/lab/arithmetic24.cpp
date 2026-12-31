#include "link24.hpp"
#include "route24.hpp"
#include "mapped24.hpp"
#include "planes24.hpp"
using namespace std;
using namespace unit24;
using namespace link24;
using namespace bank24;
int divfloor(int x,int scale){return x>=0?x/scale:-1-((-x-1)/scale);}
static int16_t table24[24][48][3][16];
static int16_t offset24[32][16];
void load(){
 ifstream f("path24/work/flat.int",ios::binary);
 f.read((char*)table24,sizeof table24);assert(f&&f.peek()==EOF);
 bank23::Data23<2,true> parent;parent.read18("path23/work/core42P.bin",0);
 for(int i=0;i<32;i++){
  int shift=(parent.exp[(i+48)/2]>>((i&1)*4))&15;
  for(int j=0;j<16;j++)offset24[i][j]=int(int8_t(parent.rest[48+i][j]))*(1<<shift);
 }
}
template<int F>void test(const string&name,ostream&out){
 Data24<F> data;data.read18("path24/work/"+name+".bin",0);
 unsigned n=0,changed=0;int mx=0;
 for(int group=0;group<48;group++){
  const auto&x=table24[F][group];
  int base0[385][16]{},base1[512][16]{};
  for(int i=0;i<=384;i++){
   int h=divfloor(clamp(i-192,-127,127)+1,2);
   for(int j=0;j<16;j++)base0[i][j]=x[0][j]+divfloor(int(x[1][j])*h+16,32);
  }
  for(int u=0;u<512;u++){
   for(int j=0;j<16;j++)base1[u][j]=divfloor(int(x[2][j])*(u/2-128)+32,64)+(F>=10?offset24[u/16][j]:0);
   for(int s=-192;s<=192;s++){
    auto d=data.head.evaluate(group,u,s);
    alignas(32)int16_t z[16];memcpy(z,&d,32);
    for(int j=0;j<16;j++){
     int a=base0[s+192][j]+base1[u][j];
     mx=max(mx,abs(a));changed+=a!=z[j];
    }
    n++;
   }
  }
 }
 assert(changed==0);
 out<<name<<','<<n<<','<<16LL*n<<','<<mx<<','<<changed<<','<<sizeof data<<','<<sizeof(Engine<F>)<<'\n';
}
int main(){
 load();ostringstream s;s<<"label,points,components,worst,disagree,fixed,object\n";
 test<2>("Axis24",s);test<7>("Fold24",s);test<10>("Band24",s);test<18>("Joint24",s);
 for(int i=0;i<512;i++){
  for(int d=-96;d<=96;d++)assert(interval(i,d)==mapped24::row(i,d));
  for(int a=-192;a<=192;a++){
   int w=route24::linear(i,route24::raw_step(a));
   assert((w+4)/8==memory(i,a));
  }
 }
 for(int d=-48;d<=48;d++)assert(interval(512,d)==mapped24::row(512,d));
 string t=s.str();p5::save5("path24/tables/arithmetic.csv",t.data(),t.size());cout<<t;
}
