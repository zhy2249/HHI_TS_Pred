#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
using namespace e101;
struct Block{int f[6],t[6],score[64];};
struct Learner{
 string name;vector<Block> p[20];int model[20]{};
 unsigned ask(const Input&x,int g,int&tests)const{
   int s=0;
   for(auto&b:p[g]){
     int j=0;
     for(int i=0;i<6;i++)j|=int(x[b.f[i]]<=b.t[i])<<i;
     s+=b.score[j];tests+=6;
   }
   int r=x[1];
   if(model[g]==0)return flow(r,s);
   if(model[g]==1)return two(r,s);
   if(model[g]==3){int d=clamp(s,-96,96);return e101::move(e101::move(r,d,17),d,17);}
   double u=(r+.5)/512.;
   return clamp(int(512*u/(u+(1-u)*exp(-clamp(s,-48,48)/32.))),0,511);
 }
 void open(const string&base,const string&n,unsigned){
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
   ofstream log(path+"current.csv");
   log<<"case,frame,method,bytes,price,reg,ep,tests,changed\n"<<setprecision(16);
   ofstream costs(path+"families.csv");costs<<"case,frame,method,syntax,events,changes,conditions,price\n"<<setprecision(16);
   for(int k=0;k<M;k++)fs::create_directories(home+"/streams/"+bank[k].name+"/"+job.key);
   for(int i=0;i<job.n;i++){
      Trace tr(root,job,i);Memory p{};
      vector<Out> enc(M);Out ref;
      vector<array<Count,20>> tbl(M);unsigned epbits=0;
      vector<uint16_t> request(tr.events.size()*M);
      for(unsigned j=0;j<tr.events.size();j++){
          const auto&a=tr.events[j];
          if(a.c==65534){ep(a,[&](unsigned x){ref.bypass(x);for(auto& u:enc)u.bypass(x);epbits++;});continue;}
          auto&n=tr.metadata(j);Input f;materialise(f,a,n,p);
          unsigned g=families[a.c];
          double price=ref.regular(a.truth,a.r,nullptr);
          for(int k=0;k<M;k++){
             auto &u=tbl[k][g];u.total++;
             const auto &b=bank[k];
             int count=0;auto q=b.ask(f,g,count);
             request[j*M+k]=q;u.lift+=price-enc[k].regular(a.truth,q,nullptr);
             u.changed+=q!=a.r;u.calls+=count;
          }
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
         store(home+"/streams/"+bank[k].name+"/"+job.key+"/"+to_string(i)+".rbsp",e.buf);
         double net=0;uint64_t tests=0,reg=0,changed=0;
         for(int g=0;g<20;g++){
            auto &u=tbl[k][g];tests+=u.calls;net+=u.lift;reg+=u.total;changed+=u.changed;
            costs<<job.key<<','<<i<<','<<bank[k].name<<','<<g<<','<<u.total<<','<<u.changed<<','<<u.calls<<','<<u.lift<<'\n';
         }
         log<<job.key<<','<<i<<','<<bank[k].name<<','<<e.buf.size()<<','<<net<<','<<reg<<','<<epbits<<','<<tests<<','<<changed<<'\n';
      }
   }
   log.close();costs.close();fs::rename(path+"current.csv",path+"complete.csv");
   cout<<job.key<<" checked"<<endl;
 }
}


