#include "trace.h"
#include "E10/Evidence.h"
#include "AtgE4.h"
#include "read.inc"
using namespace e10;
struct Gate{uint16_t id,cut;uint8_t left,right;int16_t value;};
static_assert(sizeof(Gate)==8);
using Test=array<Gate,32>;
struct Learner{
 string name;
 unsigned filter;
 vector<Test> forest[20];
 int score(const Input&x,int g,int&tests)const{
    int s=0;
    for(auto &a:forest[g]){
       auto h=a.data();
       while(h->id<Dim){tests++;h=&a[x[h->id]<=h->cut?h->left:h->right];}
       s+=h->value;
    }
    return s;
 }
 void open(const string&base,const string&n,unsigned limit){
   name=n;filter=limit;
   for(unsigned g=0;g<20;g++){
     ifstream f(base+"/"+name+"/"+to_string(g)+".trees");int count=0;f>>count;
     verify(f.good()&&count>=0&&count<=32,"forest count");
     forest[g].resize(count);
     for(auto &a:forest[g]){
        int size;f>>size;
        verify(size>0&&size<=31,"nodes");
        for(int j=0;j<size;j++){
            int i,c,l,r,v;f>>i>>c>>l>>r>>v;
            verify(f.good()&&((i>=0&&i<int(Dim)&&l>j&&r>j&&l<size&&r<size)||(i==65535&&abs(v)<32768)),"topology");
            a[j]={uint16_t(i),uint16_t(c),uint8_t(l),uint8_t(r),int16_t(v)};
        }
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
             int count=0;int raw=(b.filter==1&&!a.inter)?0:b.score(f,g,count);
             int step=clamp((369*raw+(raw<0?-32768:32768))/65536,-48,48);
             auto q=AtgE4::odds[512*(48+step)+a.r];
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
