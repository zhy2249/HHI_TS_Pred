#include "dual21.hpp"
using namespace dual21;
int main(int argc,char**argv){
 assert(argc==2);setup();string key=argv[1];auto list=files("select");
 ifstream f("path21/work/"+key+".int",ios::binary|ios::ate);assert(f);
 size_t bytes=f.tellg();assert(bytes%sizeof(Params)==0);
 vector<Params>cases(bytes/sizeof(Params));f.seekg(0);f.read((char*)cases.data(),bytes);assert(f);
 vector<string>parts(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Study d(m,"select");run16::Tape tx;tx.load(".",m,d.x,"path16/work/keys/"+pad(m.id));
  ostringstream s;s<<setprecision(17);
  for(int idx=-1;idx<int(cases.size());idx++){
   dual21::Wave p;p.prepare(".");p.source=&tx;p.rule=idx<0?nullptr:&cases[idx];p.idx=0;
   Measure w;int step=0;double task[49]{};
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int frame,int q,int y){
    if(frame!=step){if(step)w.flush();step=frame;}
    task[u.t]+=price[q][y];w.post(q,y,frame==1,e.role==37);
   });
   w.flush();assert(h==w.digest&&p.idx==d.x.n);
   s<<m.id<<','<<idx<<','<<h<<','<<w.cost<<','<<w.total<<','<<w.first<<','<<w.ep;
   for(auto z:task)s<<','<<z;s<<'\n';
  }
  parts[i]=s.str();cerr<<m.id<<endl;
 }
 string a="i,idx,hash,cost,payload,first,ep";
 for(int i=0;i<49;i++)a+=",t"+to_string(i);a+='\n';for(auto&p:parts)a+=p;
 save21(key+"_raw",a);
}
