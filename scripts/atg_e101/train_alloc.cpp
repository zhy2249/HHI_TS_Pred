#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
using namespace e101;
struct Block{int f[6],t[6],score[64];};
struct Learner{
 string name;vector<Block> p[20];int model[20]{};unsigned route;
 int ask(const Input&x,int g,int&tests)const{
   int s=0;
   for(auto&b:p[g]){
     int j=0;
     for(int i=0;i<6;i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     s+=b.score[j];tests+=6;
   }
   return s;
 }
 void open(const string&base,const string&n,unsigned k){route=k;
   name=n;
   for(int g=0;g<20;g++){
     ifstream f(base+"/"+name+"/"+to_string(g)+".code");int cnt=0;f>>model[g]>>cnt;
     verify(f.good()&&cnt>=0&&cnt<=48&&model[g]>=0&&model[g]<4,"depth");
     p[g].resize(cnt);
     for(auto &a:p[g]){
       for(int i=0;i<6;i++){
          f>>a.f[i]>>a.t[i];verify(f.good()&&a.f[i]>=0&&a.f[i]<int(Dim)&&a.t[i]>=0&&a.t[i]<65535,"bit");
       }
       for(auto &t:a.score){f>>t;verify(!f.fail()&&abs(t)<=96,"score");}
     }
   }
 }
};
#include "adapt101.h"
struct Meas{double bits=0,cur=0;unsigned count=0;};
int main(int argc,char**argv){
 verify(argc==3,"root scopes");string root=argv[1];
 vector<Job> list=pick(root,argv[2]);
 const int candidates[]={1,3,6,12,20,32};
 Learner m[6];for(int j=0;j<6;j++)m[j].open(root+"/B/menu",to_string(candidates[j]),5);
 cout<<"case,family,events,packets,delta,base\n"<<setprecision(15);
 for(auto&line:list){
    Meas M[20][6]{};
    for(int i=0;i<line.n;i++){
       e101::Adaptive drift[6];Memory p{};Trace tr(root,line,i);
       for(size_t j=0;j<tr.events.size();j++){
          auto&x=tr.events[j];if(x.c==65534)continue;
          auto&v=tr.metadata(j);Input z;materialise(z,x,v,p);int g=families[x.c];
          for(int u=0;u<6;u++){
             int tests=0,d=m[u].ask(z,g,tests);
             int q=drift[u].query(g,d,x.r,5);
             auto&m1=M[g][u];double a=(x.truth?x.r:511-x.r)+.5,b=(x.truth?q:511-q)+.5;
             m1.cur+=log2(512./a);m1.bits+=log2(a/b);m1.count++;
             drift[u].commit(g,d,x.r,q,x.truth,5);
          }
          p.observe(x.c,x.r,x.truth);
       }
    }
    for(int g=0;g<20;g++)for(int k=0;k<6;k++){
       auto&q=M[g][k];cout<<line.key<<','<<g<<','<<q.count<<','<<candidates[k]<<','<<q.bits<<','<<q.cur<<'\n';
    }
 }
}
