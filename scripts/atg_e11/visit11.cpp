#include "trace.h"
#include "E101/Evidence.h"
#include "trail.h"
#include "source11.h"
#include <random>
using namespace e101;
struct Row{std::array<uint16_t,384> a;uint16_t y;uint16_t file;};
int main(int argc,char**argv){
  verify(argc==4,"input folder scopes");
  string folder=argv[2];
  mt19937 rand(2319);auto jobs=pick(argv[1],argv[3]);
  ofstream out[20],cases(folder+"/cohort.txt");
  for(int i=0;i<20;i++)out[i].open(folder+"/"+to_string(i)+".block",ios::binary);
  unsigned counts[20]={};
  for(unsigned h=0;h<jobs.size();h++){
    auto&j=jobs[h];cases<<j.key<<'\n';
    for(int f=0;f<j.n;f++){
       Trace tr(argv[1],j,f);Memory p{};Trail trail{};posterior11::Source stream;
       for(unsigned r=0;r<tr.events.size();r++){
          const auto &a=tr.events[r];
          if(a.c==65534){ep(a,[&](int y){stream.bypass(y,1);});continue;}
          const auto old=tr.at;
          const auto&n=tr.metadata(r);if(old!=tr.at)stream.enter();
          const unsigned g=families[a.c];
          ++counts[g];
          const unsigned every=(g==12||g==13)?5:(g==10||g==7||g==16)?2:1;
          if(rand()%every==0){
              Input basic;materialise(basic,a,n,p);
              auto more=trail.read(a,p.tick);auto next=stream.read(a.c,g,p.tick);Row v;
              copy(basic.begin(),basic.end(),v.a.begin());copy(more.begin(),more.end(),v.a.begin()+240);
              copy(next.begin(),next.end(),v.a.begin()+336);v.y=a.truth;v.file=h;
              out[g].write((char*)&v,sizeof(v));
          }
          stream.commit(a.c,g,a.truth,a.r,p.tick);trail.see(a.c,a.r,a.truth,p.tick);p.observe(a.c,a.r,a.truth);
       }
    }
  }
  for(int i=0;i<20;i++)cout<<i<<' '<<counts[i]<<endl;
}
