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
     verify(f.good()&&cnt>=0&&cnt<=48&&model[g]>=0&&model[g]<5,"depth");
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
#include "tick.h"


inline bool use(int a,int span,int qp){
 return !a||(a==1?span<32:a==2?qp>92:a==3?span<12:qp>88);
}
struct Row{unsigned n=0;double price=0;};
int main(int argc,char**argv){
 verify(argc==3,"root cohorts");string root=argv[1];
 auto jobs=pick(root,argv[2]);int budget[]={2,4,7,11,16,24,32};
 Learner bank[7];for(int j=0;j<7;j++)bank[j].open(root+"/Useful/menu",to_string(budget[j]),2);
 cout<<"case,family,k,rule,n,relative_price\n"<<setprecision(15);
 for(auto&job:jobs){
    Row loss[20][7][5]{};
    for(int i=0;i<job.n;i++){
      Trace tr(root,job,i);Memory p{};Trail trail;array<array<e102::Moment,20>,35> a{};
      Out chk;
      for(unsigned j=0;j<tr.events.size();j++){
        const auto&z=tr.events[j];
        if(z.c==65534){ep(z,[&](unsigned v){chk.bypass(v);});continue;}
        chk.regular(z.truth,z.r,nullptr);
        auto&n=tr.metadata(j);Input basic;materialise(basic,z,n,p);
        auto more=trail.read(z,p.tick);array<uint16_t,336> f;
        copy(basic.begin(),basic.end(),f.begin());copy(more.begin(),more.end(),f.begin()+240);
        int g=families[z.c];
        for(int k=0;k<7;k++){
           int t=0;int d=bank[k].ask(f,g,t);for(int j2=0;j2<5;j2++){
           if(!use(j2,z.span,n.size[0]))continue;
           auto&u=a[5*k+j2][g];
           bool active=e102::active(g,2);
           int q=e102::parallel(z.r,active?u.restore(d):d);
           verify(q>=0&&q<=511,"row");
           double c=z.truth?z.r+.5:511.5-z.r;
           double trial=z.truth?q+.5:511.5-q;
           auto &v=loss[g][k][j2];v.n++;v.price+=log2(c/trial);
           if(active)u.observe(clamp(d,-24,24),q,z.truth);}
        }
        // Unrestricted causal histories on fitting windows.
        trail.see(z.c,z.r,z.truth,p.tick);p.observe(z.c,z.r,z.truth);
      }
      chk.finish();verify(chk.buf==readall<uint8_t>(job.input+"/"+to_string(i)+".rbsp"),"raw");
    }
    for(int g=0;g<20;g++)for(int k=0;k<7;k++)for(int j=0;j<5;j++)cout<<job.key<<','<<g<<','<<budget[k]<<','<<j<<','<<loss[g][k][j].n<<','<<loss[g][k][j].price<<'\n';
 }
}


