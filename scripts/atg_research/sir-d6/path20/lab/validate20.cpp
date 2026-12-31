#include "link20.hpp"
using namespace probe20;
int main(int argc,char**argv){
 assert(argc==2);setup();string part=argv[1];assert(part=="select"||part=="check");
 auto list=files(part);vector<string>out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Input x(m);Extra s(m);Prepared a;
  auto nodes=node5::readnode(node5::nnfile(m.id));
  string pos=part=="select"?"path4/work/signs/":"path12/work/signs/";
  a.load12(pos+pad(m.id)+"/phase.bin",x,s);
  run16::Tape tx;tx.load(".",m,x,"path16/work/keys/"+pad(m.id));
  Linear20 reg{};
  ifstream f("path20/work/projection.bin",ios::binary);f.seekg(15*sizeof reg);f.read((char*)&reg,sizeof reg);assert(f);
  ostringstream o;o<<setprecision(17);
  for(int trial:{-3,-2,-1,10,18}){
   link20::Wave p;p.prepare(".");
   if(trial>=0){
    ifstream data("path20/work/realloc.bin",ios::binary);
    data.seekg(trial*sizeof tx.model[1]);data.read((char*)tx.model[1],sizeof tx.model[1]);assert(data);
   }else if(trial!=-3){p.mask=(1ULL<<37)-1;p.model=trial==-1?&reg:nullptr;}
   Measure w;size_t k=0,j=0;int frame=0;
   for(size_t n=0;n<x.n;n++){
    auto e=x[n];auto&ss=s[n];int y=e.y;e.y^=1;
    if(ss.flag&32){assert(a.count.at(frame)==j);if(frame)w.flush();p.reset();frame++;}
    if(k<nodes.size()&&nodes[k].at==n)p.begin(nodes[k++]);
    if(e.role==37&&(ss.line==4160||ss.line==4648))a.v.at(j++).feed(p);
    if(e.role!=37){
     p.amount=(trial==-2||trial==-1)?0:tx.score(int(trial>=0),n,st2::family[e.c],e.role);
     e.r=prior16::predict(e.u,p.amount);
    }else p.amount=0;
    int q=p.query(e,ss);
    assert(q>=0&&q<=512&&!p.ready);
    w.post(q,y,frame==1,e.role==37);p.commit(y);
   }
   assert(j==a.v.size()&&k==nodes.size()&&frame==m.frames&&!p.hist.ongoing);
   w.flush();
   o<<m.id<<','<<trial<<','<<w.digest<<','<<w.cost<<','<<w.total<<','<<w.ep<<','<<w.first<<'\n';
  }
  out[i]=o.str();cerr<<m.id<<endl;
 }
 string z="i,id,digest,cost,payload,ep,first\n";for(auto&v:out)z+=v;keep("confirm_"+part,z);
}
