#include "link20.hpp"
using namespace probe20;
int main(int argc,char**argv){
 assert(argc>=3);setup();
 auto list=files("select");
 vector<Linear20>r(16);ifstream f("path20/work/projection.bin",ios::binary);f.read((char*)r.data(),r.size()*sizeof(Linear20));assert(f&&f.peek()==EOF);
 vector<string>text(list.size());
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Study d(m,"select");ostringstream s;s<<setprecision(17);
  for(int l=1;l<argc;l++){
   string key=l==1?"-2":string(argv[l]);int code=stoi(key);uint64_t mask=code==-2?0:((1ULL<<37)-1);
   auto pos=key.find('_');if(pos!=string::npos)mask=stoull(key.substr(pos+1),nullptr,16);
   link20::Wave p;p.prepare(".");p.model=code<0?nullptr:&r.at(code);p.mask=mask;
   Measure w;int frame=0,n=0;
   double task[49]{};double energy=0;
   int j=0;
   auto hash=d.visit(p,[&](auto&u,const Event&e,const Side&,int fr,int q,int y){
    if(fr!=frame){if(frame)w.flush();frame=fr;}
    if(u.hidden){double t=prob4(e.u);auto err=d.score[j]-p.amount;energy+=t*(1.-t)*err*err;n++;}
    task[u.t]+=price[q][y];w.post(q,y,fr==1,e.role==37);j++;
   });
   w.flush();assert(w.digest==hash);
   s<<m.id<<','<<key<<','<<code<<','<<mask<<','<<n<<','<<hash<<','<<w.cost<<','<<w.total<<','<<w.first<<','<<w.ep<<','<<energy;
   for(auto q:task)s<<','<<q;
   s<<'\n';
  }
  text[i]=s.str();cerr<<m.id<<endl;
 }
 string all="i,key,id,mask,used,digest,cost,payload,first,ep,energy";for(int i=0;i<49;i++)all+=",t"+to_string(i);
 all+='\n';for(auto&z:text)all+=z;
 keep(argv[1],all);
}
