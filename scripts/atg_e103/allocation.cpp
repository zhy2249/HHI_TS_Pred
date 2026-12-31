#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
#include "trail.h"
using namespace e101;
struct Block{int f[8],t[8],score[256];};
struct Learner{
 int prefix[20];int gain=4;
 string name;vector<Block> p[20];int model[20]{},width[20]{};unsigned route;
 int ask(const array<uint16_t,336>&x,int g,int&tests,int qp)const{
   int s=0;
   int top=qp==0?0:(qp<=94?prefix[g]:int(p[g].size()));for(auto&b:p[g]){
     if(top--<=0)break;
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
#include "cell.h"
#include "basis102.h"

#include "chord.h"
const int cuts[]={0,1,2,4,6,9,12,16,24,32};
constexpr int candidates=10;
struct Cost{double amount=0;unsigned reads=0,hits=0;};
struct Report {Cost val[20][3][candidates]{};long visits[20]{};};
int main(int argc,char**argv){
   verify(argc==5,"root split stencil out");string root=argv[1];Learner net;
   net.open(root,argv[3],4);auto jobs=pick(root,argv[2]);vector<Report> report(jobs.size());
   double price[512][2];
   for(int r=0;r<512;++r){price[r][1]=-log2((r+.5)/512.);price[r][0]=-log2((511.5-r)/512.);}
   #pragma omp parallel for schedule(dynamic)
   for(unsigned ji=0;ji<jobs.size();ji++){
      auto&job=jobs[ji];Report&out=report[ji];
      for(int i=0;i<job.n;i++){
         Trace tr(root,job,i);Memory p{};Trail trail;
         e103::Cell cells[20][3][candidates]{};
         for(unsigned j=0;j<tr.events.size();j++){
            auto &a=tr.events[j];if(a.c==65534)continue;
            auto &n=tr.metadata(j);int g=families[a.c];
            Input u;materialise(u,a,n,p);auto gap=trail.read(a,p.tick);
            trail.see(a.c,a.r,a.truth,p.tick);p.observe(a.c,a.r,a.truth);
            out.visits[g]++;
            if(!n.size[0])continue;
            array<uint16_t,336> f;
            copy(u.begin(),u.end(),f.begin());copy(gap.begin(),gap.end(),f.begin()+240);
            int score[33]={},k=0;
            for(auto&b:net.p[g]){
                int x=0;for(int h=0;h<5;h++)x|=(f[b.f[h]]<=b.t[h])<<h;
                score[k+1]=score[k]+b.score[x];++k;
            }
            bool coef=(g==12||g==13||g==16);bool dense=n.size[0]<=94;
            for(int r=0;r<(coef?3:1);r++){
                bool reject=r==1?a.span>=32:r==2?a.span>=12:false;
                if(reject)continue;
                for(int level=0;level<candidates;level++){
                   int s=dense?min(k,cuts[level]):k;
                   if(s){
                     auto &c=cells[g][r][level];
                     int v=score[s];
                     int q=e103::emit<2>(a.r,e103::live(g)?c.updateScore(v,4):v);
                     if(e103::live(g))c.arrive(clamp(v,-24,24),q,a.truth);
                     auto &z=out.val[g][r][level];z.hits++;z.reads+=s;
                     z.amount+=price[q][a.truth]-price[a.r][a.truth];
                   }
                   if(cuts[level]>=k)break;
                }
            }
         }
      }
   }
   ofstream csv(root+"/"+argv[4]);csv<<setprecision(15)<<"case,g,n,h,span,visits,hits,tables,loss\n";
   for(unsigned ji=0;ji<jobs.size();ji++)for(int g=0;g<20;g++){
      auto &o=report[ji];int n=net.p[g].size();
      for(int r=0;r<((g==12||g==13||g==16)?3:1);r++)for(int i=0;i<candidates;i++){
          auto &v=o.val[g][r][i];
          csv<<jobs[ji].key<<','<<g<<','<<n<<','<<min(cuts[i],n)<<','<<(r==1?32:r==2?12:0)<<','<<o.visits[g]<<','<<v.hits<<','<<v.reads<<','<<v.amount<<'\n';
          if(cuts[i]>=n)break;
      }
   }
}
