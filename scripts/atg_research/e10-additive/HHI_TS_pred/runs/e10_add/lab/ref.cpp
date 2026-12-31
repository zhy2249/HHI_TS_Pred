#include "trace.h"
#include "E10/Evidence.h"
#include "E10/Rows.inc"
#include "read.inc"
using namespace e10;
struct Bound{int d,l,u;};
struct Block{int f[6],t[6];Bound trans[64];};
struct Learner{
 string name;vector<Block> p[20];
 int state(const Input&x,int g,int&tests)const{
   int s=0;
   for(auto&b:p[g]){
     int j=0;
     for(int i=0;i<6;i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     auto t=b.trans[j];
     s+=t.d;tests+=6;
   }
   return clamp((s+194)>>2,0,96);
 }
 void open(const string&base,const string&n,unsigned){
   name=n;
   for(unsigned g=0;g<20;g++){
     ifstream f(base+"/"+name+"/"+to_string(g)+".add");int cnt=0,w=0;f>>cnt>>w;
     verify(f.good()&&cnt>=0&&cnt<=48&&w==6,"width");
     p[g].resize(cnt);
     for(auto &a:p[g]){
       for(int i=0;i<w;i++){
          f>>a.f[i]>>a.t[i];verify(f.good()&&a.f[i]>=0&&a.f[i]<320&&a.t[i]>=0&&a.t[i]<65535,"bit");
       }
       for(auto &t:a.trans){
          f>>t.d;t.l=0;t.u=96;verify(!f.fail()&&abs(t.d)<=96&&t.l>=0&&t.u>=t.l&&t.u<=96,"clamp");
       }
     }
   }
 }
};
struct Count{uint64_t total=0,changed=0,calls=0;double lift=0;};
int main(int argc,char**argv){
 Learner m;m.open("balanced","heavy",0);
 Trace tr("trace/"+string(argv[1])+"/0");Memory p{};
 ofstream f("reference.dat",ios::binary);
 for(unsigned j=0;j<tr.events.size();j++){
 auto&a=tr.events[j];if(a.c==65534)continue;
 auto&n=tr.metadata(j);Input x;materialise(x,a,n,p);
 unsigned g=families[a.c];int t=0;uint16_t row=odds[512*m.state(x,g,t)+a.r];
 if(g!=12){
 f.write((char*)x.data(),640);f.write((char*)&row,2);uint16_t y=a.truth;f.write((char*)&y,2);
 }
 p.observe(a.c,a.r,a.truth);
 }
}
