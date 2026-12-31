#include "prism13.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace extension12;
using namespace positions12;
struct Summary13{
 uint64_t hash=0,reg=0;
 double price0=0,delta=0;
 int touch=0,changed=0,normal=0;
 void add(int y,int u,int q,int role,int group){
  price0+=price[q][y];delta+=price[u][y]-price[q][y];
  hash=11400714819323198485ULL*hash+q;
  if(role!=37){reg=11400714819323198485ULL*reg+q;touch+=group!=0;changed+=u!=q;normal++;}
  else assert(q==u);
 }
};
void trial(const Meta&m,const Input&x,const Extra&s,const Prepared&z,const vector<Spot>&nodes,ostream&out){
 extension12::Large a;prism13::Strong h;prism13::Compact l;
 a.prepare(".");h.prepare(".");l.prepare(".");
 Summary13 score[3];size_t r=0,b=0;int frames=0;
 for(size_t t=0;t<x.n;t++){
  auto e=x[t];int y=e.y;e.y^=1;auto&v=s[t];
  if(v.flag&32){assert(r==z.count[frames]);frames++;a.reset();h.reset();l.reset();}
  if(b<nodes.size()&&nodes[b].at==t){a.begin(nodes[b]);h.begin(nodes[b]);l.begin(nodes[b]);b++;}
  if(e.role==37&&(v.line==4160||v.line==4648)){auto&f=z.v.at(r++);f.feed(a);f.feed(h);f.feed(l);}
  int u=a.query(e,v),q=h.query(e,v),w=l.query(e,v);
  assert(q>=0&&q<=512&&w>=0&&w<=512&&h.record==a.record&&l.record==a.record&&l.row==a.row&&h.row==a.row&&h.role==e.role&&l.role==e.role);
  score[0].add(y,u,u,e.role,0);score[1].add(y,u,w,e.role,e.role==37?0:l.mixer.model.map[e.c]);score[2].add(y,u,q,e.role,e.role==37?0:h.mixer.model.map[e.c]);
  a.commit(y);h.commit(y);l.commit(y);
 }
 assert(m.frames==frames&&b==nodes.size()&&r==z.v.size()&&!a.hist.ongoing&&!h.hist.ongoing&&!l.hist.ongoing);
 for(int i=0;i<3;i++){
  auto&t=score[i];assert(t.normal==m.n);
  out<<m.id<<','<<(i==0?"Axis8":i==1?"PrismS":"PrismH")<<','<<x.n<<','<<frames<<','<<t.normal<<','<<t.touch<<','<<t.changed<<','<<t.hash<<','<<t.reg<<','<<t.price0<<','<<t.delta*100/m.bits<<','<<(i==0?sizeof(a):i==1?sizeof(l):sizeof(h))<<'\n';
 }
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];auto a=files(part);vector<string>txt(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];Input x(m);Extra side(m);auto nodes=node5::readnode(node5::nnfile(m.id));ostringstream path;
  path<<(part=="check"?"path12/work/signs/":"path4/work/signs/")<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";Prepared z;z.load12(path.str(),x,side);
  ostringstream v;v<<setprecision(16);trial(m,x,side,z,nodes,v);txt[j]=v.str();if(j%4==0)cerr<<j<<endl;
 }
 string info="i,label,n,frames,regular,active,changed,digest,reg,cost,gain,object\n";
 for(auto&v:txt)info+=v;p5::save5("path13/tables/verified_"+part+".csv",info.data(),info.size());
}
