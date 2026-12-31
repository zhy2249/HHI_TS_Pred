#define NOEXTRACT
#include "extract.cpp"
#include "engine.h"
#include <iomanip>
#include <sstream>
#include <numeric>
#include <omp.h>
inline void verify(bool x,const std::string& why){if(!x)throw runtime_error(why);}
struct Raw{unsigned v,lps;};
#include "writer.inc"
#include "read.inc"
struct Job{string sc,k,p;int n;};
struct Check{unsigned tag,raw;int truth,group,score;int small=0;};
int main(int argc,char**argv){
 if(argc<8)return 1;
 const string root=argv[1],obs=argv[2],scopes=argv[3],folder=argv[4],model=argv[5];
 vector<int> masks;for(int i=7;i<argc;i++)masks.push_back(atoi(argv[i]));
 Bank joint,bare;
 joint.load(model+"/0_"+string(argv[6])+".tq");
 bare.load(model+"/1_"+string(argv[6])+".tq");
 ifstream src(root+"/files.txt");vector<Job> jobs;Job z;
 while(src>>z.sc>>z.k>>z.n>>z.p)if((","+scopes+",").find(","+z.sc+",")!=string::npos)jobs.push_back(z);
 vector<int> requests;
 #pragma omp parallel for schedule(dynamic)
 for(int id=0;id<int(jobs.size());id++){
   const auto&job=jobs[id];string base=folder+"/"+job.k;
   fs::create_directories(base);
   for(int mask:masks) fs::create_directories(base+"/"+to_string(mask));
   ofstream f(base+"/report.csv");f<<setprecision(15)<<"case,frame,mask,rbsp,regular,ep,covered,changed,nominal,interval\n";
   for(int j=0;j<job.n;j++){
     int s=masks.size();Out baseline;vector<Out> stream(s);
     vector<int> covered(s),changed(s);vector<double> price(s),nominal(s);
     vector<Check> check;
     int reg=0,byp=0;
     frame(obs+"/"+job.k,root+"/spectrum/trace/"+job.k,j,[&](const Point&a,const Region&b,const Shelf&sp,const Past&p,int g){
       if(a.c==65534){
         unsigned bits=(unsigned(a.fast)<<16)|a.r;verify(a.step>=1&&a.step<=32,"ep len");
         for(int i=int(a.step)-1;i>=0;--i){unsigned bit=(bits>>i)&1;baseline.bypass(bit);for(auto&u:stream)u.bypass(bit);byp++;}
         check.push_back({a.c,bits,int(a.step),-1,0});return;
       }
       reg++;
       int d=0,small=0;
       if(g>=0){
          auto x=describe(a,b,sp,p,g);x[86]=g;
          if(g==1)x[1]=511-x[1];
          auto sign=g==1?-1:1;
          d=sign*joint.score(x);
          small=sign*bare.score(x);
       }
       check.push_back({a.c,a.r,int(a.truth),g,d,small});
       double start=baseline.regular(a.truth,a.r,nullptr);
       for(int k=0;k<s;k++){
         bool hit=g>=0&&((masks[k]>>g)&1);int raw=hit?Book::row(a.r,masks[k]==255?small:d):int(a.r);
         price[k]+=start-stream[k].regular(a.truth,raw,nullptr);
         covered[k]+=hit;changed[k]+=raw!=a.r;
         if(raw!=a.r)nominal[k]+=log2((a.truth?raw+.5:511.5-raw)/(a.truth?a.r+.5:511.5-a.r));
       }
     });
     baseline.finish();
     auto name="/"+to_string(j)+".rbsp";
     verify(baseline.buf==load<uint8_t>(job.p+name),"baseline "+job.k+name);
     for(int k=0;k<s;k++){
       auto &enc=stream[k];enc.finish();
       pricecheck::Read inverse(enc.buf);
       for(auto&a:check){
          if(a.tag==65534){
             for(int i=a.truth-1;i>=0;i--)verify(inverse.bypass()==((a.raw>>i)&1),"EP");
          }else{
             int d=(a.group>=0&&(masks[k]>>a.group&1))?(masks[k]==255?a.small:a.score):0;
             verify(int(inverse.regular(Book::row(a.raw,d)))==a.truth,"decision");
          }
       }
       inverse.end();
       store(base+"/"+to_string(masks[k])+name,enc.buf);
       f<<job.k<<','<<j<<','<<masks[k]<<','<<enc.buf.size()<<','<<reg<<','<<byp<<','<<covered[k]<<','<<changed[k]<<','<<nominal[k]<<','<<price[k]<<'\n';
     }
   }
   cerr<<job.k<<endl;
 }
}
