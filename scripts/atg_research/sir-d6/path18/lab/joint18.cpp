#include "measure18.hpp"
#include "joint18.hpp"
int main(int argc,char**argv){
 assert(argc>2);setup();auto list=files("select");string name=argv[1];
 vector<string>txt(list.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int j=0;j<int(list.size());j++){
  auto&m=list[j];Study d(m,"select");
  ostringstream r;r<<setprecision(17);
  for(int k=1;k<argc;k++){
   string key=k==1?"ref":argv[k];learn18::Pair p;p.prepare(".");p.action(key);
   Measure w;int frame=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int n,int q,int y){
    if(n!=frame){if(frame)w.flush();frame=n;}
    w.post(q,y,n==1,e.role==37);
   });
   w.flush();assert(h==w.digest);
   r<<m.id<<','<<key<<','<<w.cost<<','<<w.total<<','<<w.first<<','<<w.ep<<','<<w.digest<<'\n';
  }
  txt[j]=r.str();cerr<<m.id<<" ok"<<endl;
 }
 string all="i,key,cost,payload,first,ep,hash\n";for(auto&z:txt)all+=z;
 p5::save5("path18/tables/"+name+".csv",all.data(),all.size());
}
