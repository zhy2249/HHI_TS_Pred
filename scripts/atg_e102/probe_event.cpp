#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
#include "trail.h"
using namespace e101;
struct Block{int f[8],t[8],score[256];};
struct Learner{
 string name;vector<Block> p[20];int model[20]{},width[20]{};unsigned route;
 int ask(const array<uint16_t,336>&x,int g,int&tests)const{
   int s=0;
   for(auto&b:p[g]){
     int j=0;
     for(int i=0;i<width[g];i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     s+=b.score[j];tests+=width[g];
   }
   return s;
 }
 void open(const string&base,const string&n,unsigned k){route=k;
   name=n;
   for(int g=0;g<20;g++){
     ifstream f(base+"/"+name+"/"+to_string(g)+".code");int cnt=0,bits;f>>model[g]>>cnt>>width[g]>>bits;verify(width[g]>=2&&width[g]<=8,"arity");
     verify(f.good()&&cnt>=0&&cnt<=48&&model[g]>=0&&model[g]<4,"depth");
     p[g].resize(cnt);
     for(auto &a:p[g]){
       int low,shift;f>>low>>shift;for(int i=0;i<width[g];i++){
          f>>a.f[i]>>a.t[i];verify(f.good()&&a.f[i]>=0&&a.f[i]<336&&a.t[i]>=0&&a.t[i]<65535,"bit");
       }
       for(int j=0;j<(1<<width[g]);j++){int &t=a.score[j];f>>t;verify(!f.fail()&&abs(t)<=96,"score");}
     }
   }
 }
};
#include "moment.h"

int main(int argc,char**argv){
 verify(argc==5,"probe case variant mode");string base=argv[1],key=argv[2],nm=argv[3];
 Learner model;model.open(base+"/Phase",nm,atoi(argv[4]));
 ofstream out(base+"/cmp/expected.bin",ios::binary);
 for(int i=0;i<3;i++){
  Memory p{};Trail trail;array<e102::Moment,20> cells{};
  Trace tr(base+"/trace/"+key+"/"+to_string(i));
  for(unsigned j=0;j<tr.events.size();j++){
    auto &a=tr.events[j];if(a.c==65534)continue;
    auto&n=tr.metadata(j);Input basic;materialise(basic,a,n,p);auto more=trail.read(a,p.tick);
    array<uint16_t,336> f{};copy(basic.begin(),basic.end(),f.begin());copy(more.begin(),more.end(),f.begin()+240);
    unsigned g=families[a.c];int tests=0;int d=model.ask(f,g,tests);auto&adj=cells[g];
    bool active=e102::active(g,model.route);
    int dd=active?adj.restore(d):d;int q=e102::prob(model.model[g],a.r,dd);
    int arr[7]={int(a.c),a.r,d,q,int(i),int(j),int(a.truth)};
    out.write((char*)arr,sizeof(arr));out.write((char*)f.data(),sizeof(f));
    if(active)adj.observe(clamp(d,-24,24),q,a.truth);
    trail.see(a.c,a.r,a.truth,p.tick);p.observe(a.c,a.r,a.truth);
  }
 }
}
