#include "law21.hpp"
using namespace try21;
int main(int argc,char**argv){
 assert(argc==2);setup();string tag=argv[1];auto models=load21(tag);
 auto a=files("select");vector<string>out(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(a.size());i++){
  auto&m=a[i];Source d(m,"select");
  ostringstream s;s<<setprecision(17);
  for(int k=-1;k<int(models.size());k++){
   Arm p;p.prepare(".");if(k>=0)p.law=&models[k];p.signs=d.signedSum.data();
   int f=0;Measure w;double task[49]{};
   uint64_t h=d.visit(p,[&](auto&u,const Event&e,const Side&,int frame,int q,int y){
    if(frame!=f){if(f)w.flush();f=frame;}
    task[u.t]+=price[q][y];w.post(q,y,frame==1,e.role==37);
   });
   w.flush();assert(h==w.digest&&p.position==d.x.n);
   s<<m.id<<','<<k<<','<<h<<','<<w.cost<<','<<w.total<<','<<w.first<<','<<w.ep;
   for(auto v:task)s<<','<<v;s<<'\n';
  }
  out[i]=s.str();cerr<<m.id<<endl;
 }
 string text="i,idx,hash,cost,payload,first,ep";for(int i=0;i<49;i++)text+=",t"+to_string(i);
 text+='\n';for(auto&r:out)text+=r;save21(tag+"_raw",text);
}
