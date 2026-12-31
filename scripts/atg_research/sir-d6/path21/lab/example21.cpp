#include "driver21.hpp"
#include "run21.hpp"
using namespace std;
static int floor_at(int x,int d){return x>=0?x/d:-((-x+d-1)/d);}
static void exact(){
 line21::Exact b;b.prepare(".");
 direct18::Wave p;p.prepare(".");
 int checks=0;
 for(int g=0;g<48;g++)for(int y=0;y<2;y++)for(int r=0;r<=512;r++){
  auto w=b.net.update<3>(g,r,y,0);
  alignas(32)int16_t v[16];_mm256_store_si256((__m256i*)v,w);
  for(int k=0;k<16;k++){assert(v[k]==2048*(int(nibble(p.net.code[8*g+2*min(3,r>>7)+y],k))-5));checks++;}
 }
 cout<<"exact "<<checks<<endl;
}
template<int F>void verify(string name){
 joint21::Engine<F,1>p;p.load18("path21/work/"+name+".data",".");
 int64_t cases=0;int largest=0;
 for(int row=0;row<384;row++)for(int y=0;y<2;y++)for(int r=0;r<=512;r++){
  int group=row%48,drive=(r==100)?13:(r*379+row)%257-128;
  int T=(r==100)?11:(r*499+row)%385-192;
  int ix=2*group+y;
  int key=2*row+y;int bank=p.net.palette[row]>>(4*y)&15;
  int d=(r==512?512:2*r+1);int innovation=64*y-((d+8)/16);
  alignas(32)int16_t b[16],old[16];
  for(int j=0;j<16;j++){
   old[j]=r==100?160:(r*131+row*331+j*1051)%32257-16128;
   b[j]=r==100?-80:(r*131+row*709+j*337)%18001-9000;
  }
  Atom f{};f.group=group;State h{};memcpy(h.h,old,32);
  p.net.template write<1>(h,f,_mm256_load_si256((const __m256i*)b),y,drive,row,r,T,0);
  for(int j=0;j<16;j++){
   int A=p.net.code[group][j][0],B=p.net.code[group][j][1],c=nibble(p.net.event[key],j);
   int L=int8_t(p.net.lut[bank][0][c]),m=p.net.lut[bank][1][c];
   int K=64*A+(64+innovation)*B;
   assert(abs(K)<=7424);
   int v=nibble(p.net.matrix[0][ix],j)-8;
   int t=0,q=0;if constexpr(F==2){t=nibble(p.net.matrix[1][ix],j)-8;q=nibble(p.net.matrix[2][ix],j)-8;}
   int delta=floor_at(K*clamp(int(b[j]),-6000,6000)+1024,2048);
   int target=8*L-delta+2*v*drive+floor_at(t*T+1,2)+64*q;
   largest=max(largest,abs(target));
   int u=clamp(target,-16128,16128);
   int z=u+floor_at(m*(old[j]-u)+128,256);
   assert(z==h.h[j]);cases++;
   if(r==100&&!row&&!j)cout<<name<<" y="<<y<<" a="<<A<<" b="<<B<<" E="<<innovation<<" K="<<K<<" L="<<L<<" m="<<m<<" v="<<v<<" t="<<t<<" q="<<q<<" delta="<<delta<<" u="<<u<<" h1="<<z<<endl;
  }
 }
 p.state.h[1]=42;p.hist.ongoing=true;p.edge.count[0]=0;p.filter.v[3]=4;p.sums[1]=4;
 for(int i=0;i<14;i++){p.adapt.pending=i;p.adapt.features=_mm256_set1_epi16(15);p.adapt.observe(3,i&1);}
 p.reset();assert(!p.state.h[1]&&!p.hist.ongoing&&!p.filter.v[3]&&!p.sums[1]&&!p.adapt.count[3]);
 for(auto x:p.adapt.memory[3].beta.u)assert(!x);
 cout<<name<<" checks="<<cases<<" max="<<largest<<endl;
}
int main(){
 setup();exact();verify<0>("ctrl1");verify<2>("ctrl9");
}
