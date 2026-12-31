#include "driver18.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
static string dir,dataDir;
template<class Arc>void point(const Meta&m,const Input&x,const Extra&s,const Prepared&z,const vector<Spot>&nodes,ostream&out){
 Arc p;p.prepare(dir);route18::Tape data;string id=to_string(m.id);id=string(3-id.size(),'0')+id;data.load(dir,m,x,dir+"/path16/work/"+dataDir+id);
 int frames=0,count=0,hit=0,publish=0,ends=0;size_t k=0,a=0;
 double cost=0,ep=0,first=0;
 vector<double>channel(49);uint64_t dig=0;
 for(size_t j=0;j<x.n;j++){
  auto e=x[j];auto&u=s[j];int y=e.y;e.y^=1;
  if(u.flag&32){assert(a==z.count.at(frames));frames++;p.reset();}
  if(k<nodes.size()&&nodes[k].at==j)p.begin(nodes[k++]);
  if(e.role==37&&(u.line==4160||u.line==4648))z.v.at(a++).feed(p);
  int q=data.predict(p,e,u,j);
  assert(!p.ready&&q>=0&&q<=512);
  if(!p.writing){
   count++;hit+=!p.hist.ongoing;
   publish+=p.adapt.count[p.adapt.group(p.t)]==(is_same_v<Arc,direct18::Wave>?3:7);
  }
  dig=dig*11400714819323198485ULL+q;
  auto fee=price[q][y];cost+=fee;channel.at(p.t)+=fee;ep+=e.role==37?fee:0;first+=frames==1?fee:0;
  p.commit(y);ends+=!p.writing&&!p.hist.ongoing;
 }
 assert(a==z.v.size()&&k==nodes.size()&&frames==m.frames&&hit==ends&&a+count==x.n);
 out<<m.id<<','<<(is_same_v<Arc,direct18::Wave>?"Wave18":is_same_v<Arc,direct18::Byte>?"Byte18":"Swift18")<<','<<x.n<<','<<frames<<','<<count<<','<<hit<<','<<publish<<','<<dig<<','<<cost<<','<<ep<<','<<first<<','<<sizeof(p);
 for(auto v:channel)out<<','<<v;out<<'\n';
}
int main(int argc,char**argv){
 assert(argc==3);setup();dir=argv[2];string part=argv[1];dataDir=(part=="ctc"?"ctckeys/":"keys/");
 assert(part=="select"||part=="check"||part=="ctc"||part=="train");
 ifstream list("work/"+(part=="ctc"?string("check"):part)+".txt");Meta item;vector<Meta>a;
 while(item.next(list))a.push_back(item);
 assert(int(a.size())==(part=="ctc"?44:part=="select"?25:part=="check"?35:77));
 vector<string>txt(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];string id=to_string(m.id);id=string(3-id.size(),'0')+id;
  auto nodes=node5::readnode(dir+"/path5/work/"+(part=="ctc"?"ctc/"+id+"/node":"nodes/"+id)+"/node.data");
  Input x(m);Extra s(m);Prepared z;
  string folder=part=="ctc"?"path12/work/ctcsigns/":part=="check"?"path12/work/signs/":"path4/work/signs/";
  z.load12(dir+"/"+folder+id+"/phase.bin",x,s);
  ostringstream w;w<<setprecision(16);point<direct18::Wave>(m,x,s,z,nodes,w);point<direct18::Byte>(m,x,s,z,nodes,w);point<direct18::Swift>(m,x,s,z,nodes,w);
  txt[j]=w.str();if(j%8==0)cerr<<j<<endl;
 }
 string t="i,label,n,frames,active,paths,published,digest,cost,ep,first,object";
 for(int i=0;i<49;i++)t+=",t"+to_string(i);
 t+="\n";for(auto&v:txt)t+=v;
 p5::save5(dir+"/path18/tables/verified_"+part+".csv",t.data(),t.size());
}
