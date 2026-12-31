#ifdef RICH
#include "rich.hpp"
#else
#include "network.hpp"
#endif
#include "bound.hpp"
int main(int argc,char**argv){
 setup5();int id=stoi(argv[1]);string name=argv[2],tag=argv[3];
 Engine m;m.load(name);ofstream out("tables/"+tag+"_bound.csv");
 out<<std::setprecision(16)<<"cid,role,n,base,feasible,upper,gap,wN,wB,bias,it\n";
 for(auto&s:panel)if(s.title==id||id==9&&s.title>=4){
  vector<curve::Item> events[38];
#ifdef RICH
  Buffer b("work/"+s.key+".rich");
#else
  Buffer b("work/"+s.key+".tok");
#endif
  for(auto[i,n]:b.spans){
   m.clear();Cell c;
   for(int j=i;j<i+n;j++){
    const auto&e=b.p[j];float d=clamp(m.predict(e,c),-2.f,2.f);
    float z0=e.role==37?0:curve::logit(e.r),z1=e.role==37?0:curve::logit(e.w);
    events[e.role].push_back({z0,d,clamp(z1-z0,-2.f,2.f),int(e.y)});
    m.commit(e,c);
   }
  }
  for(int j=0;j<38;j++){
   auto z=curve::calc(events[j]);
   out<<s.id<<','<<j<<','<<events[j].size()<<','<<-z.ref<<','<<z.best-z.ref<<','<<z.ceil0-z.ref<<','<<z.ceil0-z.best<<','<<z.y[0]<<','<<z.y[1]<<','<<z.y[2]<<','<<z.it<<'\n';
  }
  cerr<<s.id<<' '<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
