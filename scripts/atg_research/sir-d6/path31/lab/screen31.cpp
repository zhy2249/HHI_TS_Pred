#include "measure18.hpp"
#include "extra.hpp"
#include "state31.hpp"
namespace online31 {
using namespace single31;
struct Arm{
 single31::Online model;Measure value;int64_t first=0,moved=0;
};
void run(const string&tag,const string&part){
 auto ls=files(part);vector<string>log(ls.size());
 ifstream inp("path31/work/"+tag+".txt");int id;
 vector<single31::Plan>plans;single31::Plan opt{};
 while(inp>>id>>opt.level>>opt.control>>opt.step>>opt.decay>>opt.form>>opt.n){
  assert(id==plans.size()&&opt.n<=8);
  for(int j=0;j<opt.n;j++)inp>>opt.field[j];
  assert(inp);plans.push_back(opt);
 }
 assert(!plans.empty());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];::Input input(m);Extra side(m);vector<Arm>a(plans.size());Measure ref;int first=0;
  int last=-1;single31::Prior p;
  for(int j=0;j<a.size();j++)a[j].model.init(plans[j]);
  auto close=[&](){if(last<0)return;ref.flush();if(!last)first=ref.total;
   for(auto&b:a){b.value.flush();if(!last)b.first=b.value.total;}
  };
  for(int j=0;j<input.n;j++){
   auto&e=input[j];if(e.seq!=last){
    close();last=e.seq;for(auto&b:a)b.model.reset();p.reset();
   }
   if(e.role==37){ref.post(512,e.y,last==0,true);for(auto&b:a)b.value.post(512,e.y,last==0,true);continue;}
   ref.post(e.u,e.y,last==0,false);
   single31::Field f;auto t=e;t.y^=1;f.build(t,side[j],p);
   for(auto&b:a){
    single31::Online::Step pending;auto&v=b.model;
    int g=single31::bucket(v.opt.level,e.c,st2::family[e.c],e.role);
    int q=v.query(pending,f,e.u,g);
    b.moved+=(q!=e.u);b.value.post(q,e.y,last==0,false);v.finish(pending,q,e.y);
   }
   p.append(e.c,e.u,e.y);
  }close();
  ostringstream o;o<<setprecision(15);
  for(int j=0;j<a.size();j++){
   auto&d=a[j];auto&b=d.value;
   o<<m.id<<','<<j<<','<<ref.digest<<','<<ref.total<<','<<ref.cost<<','<<first<<','<<b.digest<<','<<b.total<<','<<b.cost<<','<<d.first<<','<<d.moved<<','<<d.model.hit<<','<<d.model.last<<','<<0<<'\n';
  }
  log[i]=o.str();if(i%5==0)cerr<<m.id<<endl;
 }
 string t="i,id,base_digest,base,nominal_ref,first_ref,digest,total,nominal,first,changed,clips,updates,high\n";for(auto&s:log)t+=s;
 p5::save5("path31/tables/"+tag+"_"+part+".csv",t.data(),t.size());
}
}
int main(int argc,char**argv){setup();assert(argc==3);online31::run(argv[1],argv[2]);}
