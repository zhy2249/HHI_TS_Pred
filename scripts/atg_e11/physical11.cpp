#include "trace.h"
#include "E101/Evidence.h"
#include "read.inc"
#define E11_MEASURE
#include "Aperture.h"
#include <unordered_map>
using namespace e101;
struct Learner{
 string name;unsigned route;
 void open(const string&,const string&n,unsigned k){route=k;name=n;}
 template<unsigned I> static int apply(const Point&a,const Region&n,int g){
   if(!n.size[0])return 0;
   if(g==0||g==10){
      return aperture::node<I>(g,a.c,a.inter,a.plane,a.axis,a.reverse,n.size[2]+n.size[3],n.size[10]+n.size[11],n.size[12]+n.size[13],n.spectrum[0]+n.spectrum[1]);
   }
   if(g==12||g==13)return aperture::spectral<I>(g,a.x,a.y,a.xEnd,a.yEnd,a.occupied,a.mass,a.kind,a.edge);
   return 0;
 }
 int score(const Point&a,const Region&n,int g)const{
    switch(route){
#define ARM(X) case X:return apply<X>(a,n,g);
      ARM(1) ARM(2) ARM(3) ARM(4) ARM(8) ARM(15) ARM(20)
#undef ARM
    }
    return 0;
 }
};
struct Moment {
   int n=0;
   double h=0,g=0,A=0,B=0,AA=0,BB=0,AB=0,Ay=0,By=0;
   void add(double p,double y,double a,double b){
    double w=p*(1-p),r=y-p;++n;
    h+=w;g+=r;A+=a*w;B+=b*w;
    AA+=a*a*w;BB+=b*b*w;AB+=a*b*w;
    Ay+=a*r;By+=b*r;
   }
   void collect(const Moment&s){
     if(s.h<=0)return;
     n+=s.n;AA+=s.AA-s.A*s.A/s.h;BB+=s.BB-s.B*s.B/s.h;AB+=s.AB-s.A*s.B/s.h;
     Ay+=s.Ay-s.A*s.g/s.h;By+=s.By-s.B*s.g/s.h;
   }
};
struct Data{
 unordered_map<uint64_t,Moment> strata[8];
 void add(int g,const Point&a,const Region&n){
   const int e=int(a.mass)-a.occupied,d=n.size[2]+n.size[3],l=n.size[10]+n.size[11],t=n.size[12]+n.size[13],u=n.spectrum[0]+n.spectrum[1];
   auto p=(a.r+.5)/512;auto y=a.truth;
   if((g==0||(g==10&&a.axis>=1&&a.axis<=2&&!a.reverse))&&l&&t){
      int c=g==0?a.c:9+a.axis+2*(a.plane>1);
      strata[g==10][(c*2+a.inter)*18+d].add(p,y,2*d-l-t,u);
   }
   if((g==12||g==13)&&!a.edge&&a.span&&a.position){
      uint64_t tag=((((uint64_t(a.c)*2+a.inter)*4+a.plane)*16+a.state)*32+a.r/16);
      auto b=bits(a.span);uint64_t k=((tag*16+b)*128+n.size[0]/4);
      if(g==13&&a.kind==1&&e>=0&&e<=6)strata[2+(e==0?0:e==1?1:e<4?2:3)][k*8+e].add(p,y,a.occupied,0);
      int x=a.x-1,yy=a.y-1,z=a.xEnd-1,v=a.yEnd-1;
      strata[6+(g==13)][(tag*16+b)*8+a.kind].add(p,y,aperture::slope32(x,yy)*aperture::slope32(z,v)/1024.,(int(x==0)-int(yy==0))*(int(z==0)-int(v==0)));
   }
 }
 void write(const string&path,const string&key){
    ofstream f(path+"moments.csv");f<<"case,cell,n,strata,AA,AB,BB,Ay,By\n"<<setprecision(16);
    for(int j=0;j<8;j++){Moment t;for(auto&q:strata[j])t.collect(q.second);f<<key<<','<<j<<','<<t.n<<','<<strata[j].size()<<','<<t.AA<<','<<t.AB<<','<<t.BB<<','<<t.Ay<<','<<t.By<<'\n';}
 }
};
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
   Data diagnostic;
   ofstream log(path+"current.csv");
   log<<"case,frame,method,bytes,price,reg,ep,tests,changed\n"<<setprecision(16);
   ofstream costs(path+"families.csv");costs<<"case,frame,method,syntax,events,changes,conditions,price\n"<<setprecision(16);
   for(int k=0;k<M;k++)fs::create_directories(home+"/streams/"+bank[k].name+"/"+job.key);
   for(int i=0;i<job.n;i++){
      Trace tr(root,job,i);
      vector<Out> enc(M);Out ref;
      vector<array<Count,20>> tbl(M);unsigned epbits=0;
      vector<uint16_t> request(tr.events.size()*M);
      for(unsigned j=0;j<tr.events.size();j++){
          const auto&a=tr.events[j];
          if(a.c==65534){ep(a,[&](unsigned x){ref.bypass(x);for(auto& u:enc)u.bypass(x);epbits++;});continue;}
          const auto &n=tr.metadata(j);unsigned g=families[a.c];
          if(n.size[0])diagnostic.add(g,a,n);
          double price=ref.regular(a.truth,a.r,nullptr);
          for(int k=0;k<M;k++){
             auto &u=tbl[k][g];u.total++;
             const auto &b=bank[k];
             int d=b.score(a,n,g);
             int count=1;
             unsigned q=d?e103::emit<2>(a.r,d):a.r;
             request[j*M+k]=q;u.lift+=price-enc[k].regular(a.truth,q,nullptr);
             u.changed+=q!=a.r;u.calls+=count;
          }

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
   diagnostic.write(path,job.key);log.close();costs.close();fs::rename(path+"current.csv",path+"complete.csv");
   ofstream(path+"done")<<job.key<<endl;cout<<job.key<<" checked"<<endl;
 }
}


















