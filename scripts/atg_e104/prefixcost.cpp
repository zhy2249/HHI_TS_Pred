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

struct Count{uint64_t total=0,changed=0,calls=0;double lift=0;};
int main(int argc,char**argv){
 verify(argc==4,"data tags models");
 string root=argv[1],home=root+"/"+argv[3];
 ifstream defs(home+"/order.txt");vector<Learner> bank;string nm;unsigned opt;
 while(defs>>nm>>opt){bank.emplace_back();bank.back().open(home,nm,opt);}
 const int M=int(bank.size());verify(M>0&&M<=24,"matrix");
 auto jobs=pick(root,argv[2]);
 #pragma omp parallel for schedule(dynamic)
 for(unsigned ji=0;ji<jobs.size();ji++){
   auto &job=jobs[ji];
   string path=home+"/priced/"+job.key+"/";
   fs::create_directories(path);
   if(fs::exists(path+"complete.csv")&&fs::file_size(path+"complete.csv"))continue;
   ofstream prefix(path+"prefix.u16",ios::binary);
   ofstream log(path+"current.csv");
   log<<"case,frame,method,bytes,price,reg,ep,tests,changed\n"<<setprecision(16);
   ofstream costs(path+"families.csv");costs<<"case,frame,method,syntax,events,changes,conditions,price\n"<<setprecision(16);
   for(int k=0;k<M;k++)fs::create_directories(home+"/streams/"+bank[k].name+"/"+job.key);
   for(int i=0;i<job.n;i++){
      Trace tr(root,job,i);Memory p{}; Trail trail;vector<array<e103::Cell,20>> cells(M);
      vector<Out> enc(M);Out ref;unsigned carry=0,previous=0,first=0;
      vector<array<Count,20>> tbl(M);unsigned epbits=0;
      vector<uint16_t> request(tr.events.size()*M);
      for(unsigned j=0;j<tr.events.size();j++){
          const auto&a=tr.events[j];
          if(a.c==65534){ep(a,[&](unsigned x){ref.bypass(x);for(auto& u:enc)u.bypass(x);epbits++;});continue;}
          auto&n=tr.metadata(j);Input basic;materialise(basic,a,n,p);
          auto more=trail.read(a,p.tick);array<uint16_t,336> f;
          copy(basic.begin(),basic.end(),f.begin());copy(more.begin(),more.end(),f.begin()+240);
          unsigned g=families[a.c];
          double price=ref.regular(a.truth,a.r,nullptr);
          for(int k=0;k<M;k++){
             auto &u=tbl[k][g];u.total++;
             const auto &b=bank[k];
             int count=0;int d=b.ask(f,g,count,n.size[0],a.span);
             auto &adj=cells[k][g];bool active=e103::live(g);
             int dd=active?adj.updateScore(d,b.route):d;
             unsigned q=count?e103::emit<2>(a.r,dd):a.r;
             if(count&&active)adj.arrive(clamp(d,-24,24),q,a.truth);
             verify(M==1,"one compiled row predictor");
             if(carry==1 && a.c>=10 && a.c<25){
                uint16_t proof[5]={uint16_t(previous),uint16_t(q),uint16_t(first),uint16_t(i),uint16_t(a.truth)};
                prefix.write((char*)proof,sizeof(proof));
             }
             carry=a.c<10&&a.truth&&j+1<tr.events.size()&&tr.events[j+1].c!=65534&&
                 (tr.at>=tr.nodes.size()||tr.nodes[tr.at].index>j+1);
             previous=q;first=enc[k].v;
             request[j*M+k]=q;u.lift+=price-enc[k].regular(a.truth,q,nullptr);
             u.changed+=q!=a.r;u.calls+=count;
          }
          trail.see(a.c,a.r,a.truth,p.tick);
          p.observe(a.c,a.r,a.truth);
      }
      ref.finish();verify(ref.buf==readall<uint8_t>(job.input+"/"+to_string(i)+".rbsp"),"baseline");
      for(int k=0;k<M;k++){
         Out &e=enc[k];e.finish();
         pricecheck::Read inverse(e.buf);
         for(unsigned j=0;j<tr.events.size();j++){
            const auto&a=tr.events[j];
            if(a.c==65534)ep(a,[&](unsigned x){verify(inverse.bypass()==x,"EP mismatch");});
            else verify(inverse.regular(request[j*M+k])==a.truth,"regular mismatch");
         }
         inverse.end();
         verify(e.buf==readall<uint8_t>(root+"/Axis/streams/wide/"+job.key+"/"+to_string(i)+".rbsp"),"same coded path");
         double net=0;uint64_t tests=0,reg=0,changed=0;
         for(int g=0;g<20;g++){
            auto &u=tbl[k][g];tests+=u.calls;net+=u.lift;reg+=u.total;changed+=u.changed;
            costs<<job.key<<','<<i<<','<<bank[k].name<<','<<g<<','<<u.total<<','<<u.changed<<','<<u.calls<<','<<u.lift<<'\n';
         }
         log<<job.key<<','<<i<<','<<bank[k].name<<','<<e.buf.size()<<','<<net<<','<<reg<<','<<epbits<<','<<tests<<','<<changed<<'\n';
      }
   }
   prefix.close();log.close();costs.close();fs::rename(path+"current.csv",path+"complete.csv");
   cout<<job.key<<" checked"<<endl;
 }
}












