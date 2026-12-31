#include "spatial12.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace extension12;
using namespace positions12;
static string basedir;
template<bool Lite>void trial(const Meta&m,const Input&x,const Extra&s,const Prepared&z,const vector<Spot>&nodes,ostream&out){
 Predictor<Lite>p;p.prepare(basedir);uint64_t hash=0,shadow=0,signhash=0;size_t a=0,b=0;
 int cnt=0,frames=0,touched=0,publish=0,paths=0;double bits=0,old=0,gain[2]{},early=0;int blocks=0,carried=0;
 for(size_t t=0;t<x.n;t++){
  auto e=x[t];int y=e.y;e.y^=1;auto&v=s[t];
  if(v.flag&32){assert(a==z.count[frames]);frames++;p.reset();}
  if(b<nodes.size()&&nodes[b].at==t)p.begin(nodes[b++]);
  bool raw=e.role==37&&(v.line==4160||v.line==4648);
  if(raw)z.v.at(a++).feed(p);
  int r=p.query(e,v),u=raw?512:r;assert(raw==p.writing&&!p.ready&&r>=0&&r<=512);
  bits+=price[r][y];old+=price[u][y];if(raw){
   blocks+=z.v[a-1].start();early+=!e.seq?1.-price[r][y]:0;carried+=!z.v[a-1].start();cnt+=r!=512;gain[v.line==4160]+=1-price[r][y];signhash=11400714819323198485ULL*signhash+r;
   for(int i=0;i<(Lite?4:6);i++)touched+=int(p.signedKernel.cnt[i]);
  }else publish+=p.adapt.count[p.t]==3;
  hash=hash*11400714819323198485ULL+r;shadow=shadow*11400714819323198485ULL+u;
  p.commit(y);paths+=!raw&&!p.hist.ongoing;
 }
 assert(m.frames==frames&&b==nodes.size()&&a==z.v.size()&&!p.hist.ongoing&&abs((old-bits)-(gain[0]+gain[1]))<.001);
 out<<m.id<<','<<(Lite?"Axis4":"Axis8")<<','<<x.n<<','<<frames<<','<<x.n-a<<','<<paths<<','<<publish<<','<<a<<','<<cnt<<','<<touched<<','<<gain[0]<<','<<gain[1]<<','<<sizeof(p)<<','<<sizeof(p.signedKernel)<<','<<shadow<<','<<signhash<<','<<hash<<','<<old<<','<<bits<<','<<early<<','<<blocks<<','<<carried<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc==3);string part=argv[1];basedir=argv[2];assert(part=="check"||part=="ctc");
 ifstream inv("work/check.txt");vector<Meta>a;Meta tmp;while(tmp.next(inv))a.push_back(tmp);assert(a.size()==(part=="check"?35:44));vector<string>txt(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];Input x(m);Extra side(m);string id=to_string(m.id);id=string(3-id.size(),'0')+id;
  auto nodes=node5::readnode(basedir+"/path5/work/"+(part=="ctc"?"ctc/"+id+"/node":"nodes/"+id)+"/node.data");ostringstream path;
  path<<basedir<<(part=="check"?"/path12/work/signs/":"/path12/work/ctcsigns/")<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";Prepared z;z.load12(path.str(),x,side);
  ostringstream v;v<<setprecision(16);trial<false>(m,x,side,z,nodes,v);trial<true>(m,x,side,z,nodes,v);txt[j]=v.str();if(j%8==0)cerr<<j<<endl;
 }
 string info="i,label,n,frames,active,paths,published,raw,converted,links,outside,inside,object,signed_object,inner,signhash,digest,base,cost,early,planes,carried\n";
 for(auto&v:txt)info+=v;p5::save5(basedir+"/path12/tables/sites_"+part+".csv",info.data(),info.size());
}
