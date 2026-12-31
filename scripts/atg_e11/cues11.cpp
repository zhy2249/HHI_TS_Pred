#include "domain11.h"
#include <random>
using namespace e101;
using Words=std::array<uint8_t,48>;
inline bool key(int g){return(g>=10&&g<=13)||g==16;}
int main(int argc,char**argv){
 verify(argc==3,"frozen codes,private directory");
 string old=argv[1],root=argv[2],d=root+"/cues";fs::create_directories(d);
 vector<Words> bank[20];
 uint64_t seen[20]{};mt19937 rng(120710),check(2319);
 for(int task=0;task<=1;++task){
   string sub=task?"dev":"fit";
   ofstream mini[20];
   for(int g=0;g<20;g++)if(key(g))mini[g].open(d+"/"+sub+to_string(g)+".extra",ios::binary);
   auto jobs=pick(old,task?"main":"fit,transfer");
   if(task)check.seed(2319);
   for(auto &item:jobs)for(int i=0;i<item.n;i++){
     Trace tr(old,item,i);auto file=root+"/spectrum/trace/"+item.key+"/"+to_string(i)+".spectrum";vector<Words>vals;if(fs::file_size(file))vals=readall<Words>(file);size_t at=0;
     for(unsigned j=0;j<tr.events.size();j++){
       auto&a=tr.events[j];if(a.c==65534){continue;}
       const auto g=families[a.c];Words v{}; if(key(g)){verify(at<vals.size(),"alignment");v=vals[at++];}
       if(!task){
          unsigned long total=++seen[g],cap=(g==12||g==13)?1050000:680000;
          unsigned long slot=total<=cap?total-1:uniform_int_distribution<unsigned long>(0,total-1)(rng);
          if(key(g)&&slot<cap){if(slot>=bank[g].size())bank[g].emplace_back();bank[g][slot]=v;}
       }
       const unsigned every=(g==12||g==13)?5:(g==10||g==7||g==16)?2:1;
       if(check()%every==0&&key(g)){
          unsigned short c[]={a.c,a.r,a.truth};
          mini[g].write((char*)c,sizeof(c));mini[g].write((char*)v.data(),48);
       }
       
     }
     verify(at==vals.size(),"surplus records");
   }
 }
 for(int g=0;g<20;g++)if(key(g))store(d+"/"+to_string(g)+".u8",bank[g]);
}


