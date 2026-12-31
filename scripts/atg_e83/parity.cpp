// Compare the slow textual law, the deployed branch tree and the compiled S2 extension.
#include "probe.hpp"
#include "model.hpp"
#include "Atg83Direct.h"
#include <iostream>
#include <fstream>
#include <sstream>
#include <cstring>
#include <stdexcept>
using namespace e8;
#include "extend.inc"
static_assert(sizeof(e8::View)==sizeof(AtgPath::View));
static_assert(sizeof(Atg83::Evidence)==148);
int main(int argc,char**argv){
 if(argc<3)throw std::runtime_error("parity RUN list ...");
 std::string root=argv[1];
 core.read(root+"/base.tbl");
 teacher83.read(root+"/selected.tbl");
 Policy model[2];
 model[0].read(root+"/plainwide.tbl");
 model[1].read(root+"/sparse83.tbl");
 std::cout<<"cohort,case,frames,events,full_changed,lean_changed,full_feedback,lean_feedback,hash_full,hash_lean\n";
 for(int k=2;k<argc;++k){
  std::ifstream file(root+"/"+argv[k]+".txt");
  if(!file)throw std::runtime_error("manifest");
  std::string role,name;unsigned n;
  while(file>>role>>name>>n){
   unsigned long long count=0,hash[2]={},changed[2]={},feedback[2]={};
   for(unsigned j=0;j<n;++j){
    std::string pre=root+"/data/"+name+"/"+std::to_string(j);
    std::ifstream raw(pre+".ev",std::ios::binary),views(pre+".view",std::ios::binary),aux(pre+".extra",std::ios::binary);
    e8::Raw x{};
    e8::View a{};
    Atg83::Evidence e{};
    AtgPath::State slow[2]{},direct[2]{};
    Atg83::Calibration cal[2]{};
    Atg83::Flow state{};
    Path p{};
    for(int m=0;m<2;++m)slow[m].mode=direct[m].mode=5+m;
    while(raw.read((char*)&x,sizeof x)){
      if(x.ctx==65534){
        for(int m=0;m<2;++m){slow[m].ep(x.x,1);direct[m].ep(x.x,1);}
        p.ep(x.x);continue;
      }
      if(x.ctx==65535)continue;
      if(!views.read((char*)&a,sizeof a)||!aux.read((char*)&e,sizeof e))throw std::runtime_error("truncated view");
      const unsigned c=x.ctx,q=x.st>>6,y=x.x,g=family(c);
      const int d=p.adjust(c);
      Features z(p,c,q,a,d);
      unsigned anchor=teacher83.eval(c,q,d,z);
      state.begin(a.node,a.tu);
      extend(z,a,e,anchor,c,g,state,q);
      for(unsigned m=0;m<2;++m){
        auto &b=slow[m],&v=direct[m];
        std::memcpy(&b.a,&a,sizeof(a));
        v.a=b.a;v.evidence=b.evidence=e;
        unsigned v1= b.row(c,q,x.v);
        if(v1!=anchor)throw std::runtime_error("frozen E8.2 disagreement");
        v1=Atg83::project(b,c,q,v1);
        Atg83Direct::Pending upd;
        const unsigned fast=Atg83Direct::row83(v,c,q,g,upd);
        const unsigned rawq=model[m].eval(c,anchor,0,z);
        const unsigned ref=core.row(rawq,cal[m].before(g,q,anchor,rawq,2));
        if(ref!=v1||ref!=fast||ref>511)throw std::runtime_error(name+" row "+std::to_string(count));
        changed[m]+=anchor!=ref;feedback[m]+=rawq!=ref;
        hash[m]=hash[m]*1099511628211ULL+(c<<10)+2*ref+y;
        Atg83::observe(b,c,q,y);b.push(c,q,y);
        upd.finish(y);Atg82::push(v,c,q,y,g);
        cal[m].commit(y);
        if(std::memcmp(b.control.channel,v.control.channel,sizeof(v.control.channel))||
           std::memcmp(cal[m].channel,v.control.channel,sizeof(v.control.channel))||b.history!=v.history)
          throw std::runtime_error("calibration successor disagreement");
      }
      state.commit(g,q,anchor,y);
      p.push(c,q,a,y);++count;
    }
    if(x.ctx!=65535||!x.x||views.peek()!=EOF||aux.peek()!=EOF)throw std::runtime_error("terminal");
   }
   std::cout<<argv[k]<<','<<name<<','<<n<<','<<count<<','<<changed[0]<<','<<changed[1]<<','<<feedback[0]<<','<<feedback[1]<<','<<hash[0]<<','<<hash[1]<<std::endl;
  }
 }
 std::cerr<<"State "<<sizeof(AtgPath::State)<<" bytes; evidence "<<sizeof(Atg83::Evidence)<<"; calibration "<<sizeof(Atg83::Calibration)<<"\n";
}
