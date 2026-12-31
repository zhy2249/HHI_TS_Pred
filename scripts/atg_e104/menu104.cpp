#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
#include "trail.h"
using namespace e101;
struct Block{int f[8],t[8],score[256];};
struct Learner{
 int prefix[20],bound[20];int gain=4;
 string name;vector<Block> p[20];int model[20]{},width[20]{};unsigned route;
 int ask(const array<uint16_t,336>&x,int g,int&tests,int qp,int span)const{
   int s=0;
   if(bound[g]>0&&span>=bound[g])return 0;
   int top=qp==0?0:(qp<=94?prefix[g]:int(p[g].size()));for(auto&b:p[g]){
     if(top--<=0)break;
     int j=0;
     for(int i=0;i<width[g];i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     s+=b.score[j];tests+=width[g];
   }
   return s;
 }
 void open(const string&base,const string&n,unsigned k){route=k;
   name=n;ifstream rules(base+"/"+name+"/rules");for(int&i:prefix)rules>>i;for(int&i:bound)rules>>i;verify(rules.good(),"prefix");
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
#include "chord.h"
#include "basis102.h"


struct Count {int count=0;double saving=0;};
int main(int argc,char **argv){
 verify(argc==2,"root");string root=argv[1],home=root+"/Menu";
 vector<Learner> bank;string nm;ifstream roster(home+"/list.txt");while(roster>>nm){
    bank.emplace_back();bank.back().open(root,nm,4);
 }
 const int M=int(bank.size());verify(M>0,"input model");
 auto jobs=pick(root,"fit,transfer,main");
 double cost[512][2];for(int r=0;r<512;++r){cost[r][0]=-log2((511.5-r)/512);cost[r][1]=-log2((r+.5)/512);}
 #pragma omp parallel for schedule(dynamic)
 for(int ji=0;ji<(int)jobs.size();ji++){
    const Job&job=jobs[ji];
    auto path=home+"/"+job.key+".csv";
    if(fs::exists(path)&&fs::file_size(path)>0)continue;
    vector<array<array<Count,2>,20>> rec(M);
    for(int i=0;i<job.n;++i){
       Trace tr(root,job,i);Memory p{};Trail trail;vector<array<e103::Cell,20>> cells(M);int level=-1;
       for(unsigned j=0;j<tr.events.size();j++){
          const auto&a=tr.events[j];if(a.c==65534)continue;
          const auto&n=tr.metadata(j);
          Input basic;materialise(basic,a,n,p);auto more=trail.read(a,p.tick);
          array<uint16_t,336> f;
          copy(basic.begin(),basic.end(),f.begin());copy(more.begin(),more.end(),f.begin()+240);
          unsigned g=families[a.c];
          if(n.size[0]){
             const int h=n.size[0]>94;
             if(level<0){level=h;}verify(level==h,"no tier change within the arithmetic stream");
             for(int k=0;k<M;k++){
                auto &q=rec[k][g][h];q.count++;
                int count=0;int d=bank[k].ask(f,g,count,n.size[0],a.span);
                if(!count)continue;
                const bool adapt=e103::live(g);auto& adj=cells[k][g];
                int y=e103::emit<2>(a.r,adapt?adj.updateScore(d,4):d);
                if(adapt)adj.arrive(clamp(d,-24,24),y,a.truth);
                q.saving+=cost[a.r][a.truth]-cost[y][a.truth];
             }
          }
          trail.see(a.c,a.r,a.truth,p.tick);p.observe(a.c,a.r,a.truth);
       }
    }
    ofstream f(path+".part");f<<"model,family,high,events,depth,price\n"<<setprecision(17);
    for(int k=0;k<M;k++)for(int g=0;g<20;g++)for(int h=0;h<2;h++){
        const auto &c=rec[k][g][h];
        f<<bank[k].name<<','<<g<<','<<h<<','<<c.count<<','<<(h?(int)bank[k].p[g].size():bank[k].prefix[g])<<','<<c.saving<<'\n';
    }
    f.close();fs::rename(path+".part",path);cout<<job.key<<endl;
 }
}
