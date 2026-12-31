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

#include "cell.h"
static const int N[]={2,4,6,9,12,16,20,25,32};
static const int P[]={0,1,2,3,4,6,9,12,16,20,25,32};
struct Price{double value[2][20][9][12]{};unsigned cnt[2][20]{};};
double bits1[2][512];
int main(int argc,char**argv){
  verify(argc==5,"root cohorts source out");string root=argv[1],name=argv[3];
  auto jobs=pick(root,argv[2]);vector<Price> total(jobs.size());
  Learner all[9];
  for(int j=0;j<9;j++)all[j].open(root+"/Front/"+name,to_string(N[j]),2);
  // All prefix scores share the threshold stream, but have different codebooks and phase histories.
  for(int n=0;n<9;n++)for(int g=0;g<20;g++)for(int j=0;j<N[n];j++){
    for(int i=0;i<5;i++){
       auto a=all[n].p[g][j],b=all[8].p[g][j];verify(a.f[i]==b.f[i]&&a.t[i]==b.t[i],"prefix addressing");
    }
  }
  for(int r=0;r<512;r++)for(int y=0;y<2;y++)bits1[y][r]=-log2((y?r+.5:511.5-r)/512.);
  #pragma omp parallel for schedule(dynamic)
  for(unsigned ji=0;ji<jobs.size();ji++){
   auto job=jobs[ji];auto &price=total[ji];
   for(int i=0;i<job.n;i++){
    e103::Cell ctx[20][9][12]{};Trace tr(root,job,i);Memory p{};Trail trail;
    int regime=-1;
    for(unsigned j=0;j<tr.events.size();j++){
       auto &a=tr.events[j];if(a.c==65534)continue;
       auto &n=tr.metadata(j);unsigned g=families[a.c];
       Input u;materialise(u,a,n,p);auto more=trail.read(a,p.tick);
       trail.see(a.c,a.r,a.truth,p.tick);p.observe(a.c,a.r,a.truth);
       if(!n.size[0])continue;
       int lane=n.size[0]<=94;verify(regime<0||lane==regime,"constant QP class");regime=lane;
       price.cnt[lane][g]++;
       array<uint16_t,336> f;copy(u.begin(),u.end(),f.begin());copy(more.begin(),more.end(),f.begin()+240);
       int addr[32]{};
       for(int j=0;j<32;j++){
         auto &b=all[8].p[g][j];
         for(int k=0;k<5;k++)addr[j]|=(f[b.f[k]]<=b.t[k])<<k;
       }
       for(int k=0;k<9;k++){
          int v=0,w=0;
          for(int h=1;P[h]<=N[k];h++){
             while(w<P[h]){v+=all[k].p[g][w].score[addr[w]];w++;}
             if(lane||P[h]==N[k]){
                auto &m=ctx[g][k][h];bool act=e103::live(g);
                int q=e102::parallel(a.r,act?m.updateScore(v,4):v);
                if(act)m.arrive(clamp(v,-24,24),q,a.truth);
                price.value[lane][g][k][h]+=bits1[a.truth][q]-bits1[a.truth][a.r];
             }
             if(P[h]==N[k])break;
          }
       }
    }
   }
   cout<<job.key<<" ready"<<endl;
  }
  ofstream out(root+"/"+argv[4]);out<<"case,lane,group,limit,k,h,n,delta\n"<<setprecision(15);
  for(unsigned ji=0;ji<jobs.size();ji++)for(int g=0;g<20;g++)for(int k=0;k<9;k++)for(int h=0;h<12;h++){
    if(P[h]>N[k])break;
    for(int lane=0;lane<2;lane++)if(lane||P[h]==N[k])out<<jobs[ji].key<<','<<lane<<','<<g<<','<<N[k]<<','<<k<<','<<P[h]<<','<<total[ji].cnt[lane][g]<<','<<total[ji].value[lane][g][k][h]<<'\n';
  }
}
