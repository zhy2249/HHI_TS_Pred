#include "domain11.h"
#include <random>
using namespace e101;
int main(int argc,char**argv){
 verify(argc==3,"frozen codes,private directory");
 string old=argv[1],root=argv[2],d=root+"/layer";fs::create_directories(d);
 vector<layers::New> bank[20];
 uint64_t seen[20]{};mt19937 rng(120710),check(2319);
 for(int task=0;task<=1;++task){
   string sub=task?"dev":"fit";
   ofstream mini[20];
   for(int g=0;g<20;g++)mini[g].open(d+"/"+sub+to_string(g)+".extra",ios::binary);
   auto jobs=pick(old,task?"main":"fit,transfer");
   if(task)check.seed(2319);
   for(auto &item:jobs)for(int i=0;i<item.n;i++){
     Trace tr(old,item,i);layers::Domain h(root,item,i);verify(h.view.size()==tr.nodes.size(),"spatial trace");
     for(unsigned j=0;j<tr.events.size();j++){
       auto&a=tr.events[j];if(a.c==65534){h.update(a);continue;}
       const auto g=families[a.c];auto v=h.lookup(tr,j);
       if(!task){
          unsigned long total=++seen[g],cap=(g==12||g==13)?1050000:680000;
          unsigned long slot=total<=cap?total-1:uniform_int_distribution<unsigned long>(0,total-1)(rng);
          if(slot<cap){if(slot>=bank[g].size())bank[g].emplace_back();bank[g][slot]=v;}
       }
       const unsigned every=(g==12||g==13)?5:(g==10||g==7||g==16)?2:1;
       if(check()%every==0){
          unsigned short c[]={a.c,a.r,a.truth,v[0],v[16]};
          mini[g].write((char*)c,sizeof(c));mini[g].write((char*)&v[48],160);
       }
       h.update(a);
     }
   }
 }
 for(int g=0;g<20;g++)store(d+"/"+to_string(g)+".u16",bank[g]);
}
