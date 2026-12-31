#include "domain11.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
#include "trail.h"
using namespace e101;

struct Cut11 {uint16_t f,t;int16_t l,r;};
struct Tree {
  Cut11 a[26];int16_t b[26];
  int read(const array<uint16_t,512>& x,int&tests)const{
      int i=0;
      while(i>=0){auto&e=a[i];++tests;i=x[e.f]<=e.t?e.l:e.r;}
      return b[-1-i];
  }
};
struct Learner{
  string name;
  int route=0;
  vector<Tree> tree[20];
  void open(const string&base,const string&n,unsigned k){
     route=k;name=n;
     for(int i=0;i<20;i++){
       ifstream f(base+"/"+n+"/"+to_string(i)+".code");
       int cnt;f>>cnt;verify(f.good()&&cnt>0&&cnt<=80,"invalid ensemble");
       tree[i].resize(cnt);
       for(auto&t:tree[i]){
         int sz;f>>sz;verify(f.good()&&sz>=2&&sz<=26,"leaves");
         for(int j=0;j<sz-1;j++){auto &v=t.a[j];f>>v.f>>v.t>>v.l>>v.r;verify(v.f<512&&f.good(),"node");}
         for(int j=0;j<sz;j++){f>>t.b[j];verify(f.good(),"leaf");}
       }
     }
  }
};
#include "cell.h"
#include "chord.h"
#include "basis102.h"

struct Count{uint64_t total=0,changed=0,calls=0;double lift=0;};
int main(int argc,char**argv){
 verify(argc==5,"data tags models");
 string root=argv[1],home=string(argv[4])+"/"+argv[3];
 ifstream defs(home+"/order.txt");vector<Learner> bank;string nm;unsigned opt;
 while(defs>>nm>>opt){bank.emplace_back();bank.back().open(home,nm,opt);}
 const int M=int(bank.size());verify(M>0&&M<=24,"matrix");
 auto jobs=pick(root,argv[2]);
 #pragma omp parallel for schedule(dynamic)
 for(unsigned ji=0;ji<jobs.size();ji++){
   auto &job=jobs[ji];
   string path=home+"/priced/"+job.key+"/";
   fs::create_directories(path);
   if(fs::exists(path+"done")&&fs::file_size(path+"done"))continue;
   ofstream log(path+"current.csv");
   log<<"case,frame,method,bytes,price,reg,ep,tests,changed\n"<<setprecision(16);
   ofstream costs(path+"families.csv");costs<<"case,frame,method,syntax,events,changes,conditions,price\n"<<setprecision(16);
   for(int k=0;k<M;k++)fs::create_directories(home+"/streams/"+bank[k].name+"/"+job.key);
   for(int i=0;i<job.n;i++){
      Trace tr(root,job,i);layers::Domain z(argv[4],job,i);string sn=string(argv[4])+"/spectrum/trace/"+job.key+"/"+to_string(i)+".spectrum";
      vector<array<uint8_t,48>> ext;if(fs::file_size(sn))ext=readall<array<uint8_t,48>>(sn);size_t at=0;
      auto &p=z.p;auto&trail=z.trail;vector<array<e103::Cell,20>> cells(M);
      vector<Out> enc(M);Out ref;
      vector<array<Count,20>> tbl(M);unsigned epbits=0;
      vector<uint16_t> request(tr.events.size()*M);
      for(unsigned j=0;j<tr.events.size();j++){
          const auto&a=tr.events[j];
          if(a.c==65534){z.update(a);ep(a,[&](unsigned x){ref.bypass(x);for(auto& u:enc)u.bypass(x);epbits++;});continue;}
          auto unique=z.lookup(tr,j);auto&n=tr.metadata(j);Input basic;materialise(basic,a,n,p);
          auto more=trail.read(a,p.tick);array<uint16_t,512> f{};
          copy(basic.begin(),basic.end(),f.begin());copy(more.begin(),more.end(),f.begin()+240);copy(unique.begin(),unique.end(),f.begin()+336);
          unsigned g=families[a.c];
          if((g>=10&&g<=13)||g==16){verify(at<ext.size(),"detail missing");copy(ext[at].begin(),ext[at].end(),f.begin()+464);++at;}
          double price=ref.regular(a.truth,a.r,nullptr);
          int score[4]{},spent[4]{};
          if(n.size[0]){
            int i=0,sum=0,expense=0;
            for(auto &t:bank[0].tree[g]){sum+=t.read(f,expense);++i;
              if(i%20==0||i==int(bank[0].tree[g].size())){score[(i-1)/20]=(sum+8)>>4;spent[(i-1)/20]=expense;}
            }
          }
          for(int k=0;k<M;k++){
             auto &u=tbl[k][g];u.total++;
             const auto &b=bank[k];
             int count=spent[k];int d=score[k];
             auto &adj=cells[k][g];bool active=e103::live(g);
             int dd=active?adj.updateScore(d,b.route):d;
             unsigned q=count?e103::emit<2>(a.r,dd):a.r;
             if(count&&active)adj.arrive(clamp(d,-24,24),q,a.truth);
             request[j*M+k]=q;u.lift+=price-enc[k].regular(a.truth,q,nullptr);
             u.changed+=q!=a.r;u.calls+=count;
          }
          z.update(a);
      }
      verify(at==ext.size(),"surplus");ref.finish();verify(ref.buf==readall<uint8_t>(job.input+"/"+to_string(i)+".rbsp"),"baseline");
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
   ofstream(path+"done")<<job.key<<endl;cout<<job.key<<" checked"<<endl;
 }
}
















