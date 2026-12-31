#include "pulse11.hpp"
#include "integer10p.hpp"
#include "links7.hpp"
using namespace path7;
using namespace path8;
struct Fee{int n=0,changed=0,read=0,write=0,axis=0,mix=0,sat=0,trigger=0;
 double bits=0,early=0;int active=0,publishes=0,polar=0;};
template<bool wide>void run(const Meta&m,const string&root,const vector<Spot>&nodes,ostream&out){
 Input x(m);Extra z(m);Fee slots[49]{};
 pulse11::Decoder<!wide> p;p.prepare(root);edge7::Host9<false,false> old;old.boot(root);
 unsigned ix=0;uint64_t before=0,after=0;int peak=0,maxb=0;
 for(size_t i=0;i<x.n;i++){
  auto e=x[i];auto&b=z[i];int y=e.y;e.y=1-y;
  if(b.flag&32){p.reset();old.reset();}
  if(ix<nodes.size()&&nodes[ix].at==i){p.begin(nodes[ix]);old.begin(nodes[ix++]);}
  bool start=!p.hist.ongoing;
  int q=p.query(e,b),r=old.query(e,b);
  auto&t=slots[p.t];t.n++;t.changed+=r!=q;
  double h=price[r][y]-price[q][y];t.bits+=h;t.early+=!e.seq?h:0;
  before=before*11400714819323198485ULL+r;after=after*11400714819323198485ULL+q;
  auto&f=p.filter;bool live=!p.word.pass();
  t.active+=live;t.publishes+=live&&p.adapt.count[p.t]==3;t.polar+=live&&q!=p.record;
  if(start&&live){
   t.trigger++;t.read+=f.used;
   int k=target(p.word,p.t,true),base=old.filter.start[k];
   for(int j=0;j<f.used;j++){
    t.axis+=old.filter.addr[base+j].kind==6;t.mix+=old.filter.addr[base+j].kind==7;
   }
  }
  p.commit(y);old.commit(y);
  if(!p.hist.ongoing&&live){
   t.write+=f.used;
   for(int j=0;j<f.used;j++){int v=abs(int(f.v[f.where[j]]));peak=max(peak,v);t.sat+=v==32767;}
   maxb=max(maxb,abs(f.delta+fix3::roundi(11LL*f.mass*f.shift,18)));
  }
 }
 assert(ix==nodes.size()&&!p.hist.ongoing);
 for(int t=0;t<49;t++){
  auto&u=slots[t];
  out<<m.id<<','<<(wide?"Pulse8":"Pulse4")<<','<<t<<','<<u.n<<','<<u.changed<<','<<u.trigger<<','<<u.read<<','<<u.write<<','<<u.axis<<','<<u.mix<<','<<u.sat<<','<<peak<<','<<maxb<<','<<u.bits<<','<<u.early<<','<<u.active<<','<<u.publishes<<','<<u.polar<<','<<before<<','<<after<<'\n';
 }
}
int main(int argc,char**argv){
 assert(argc==3);string root=argv[1],tag=argv[2];setup();bool ctc=tag=="ctc";vector<Meta>list;ifstream input("work/check.txt");Meta item;while(item.next(input))list.push_back(item);assert(list.size()==(ctc?44:35));
 vector<string>rows(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(list.size());j++){
  auto&m=list[j];string i=to_string(m.id);i=string(3-i.size(),'0')+i;
  auto v=node5::readnode(root+"/path5/work/"+(ctc?"ctc/"+i+"/node":"nodes/"+i)+"/node.data");
  ostringstream o;o<<setprecision(16);run<false>(m,root,v,o);run<true>(m,root,v,o);rows[j]=o.str();
 }
 ofstream out(root+"/path11/tables/sites_"+tag+".csv");out<<"i,label,task,n,changed,paths,read,write,axis,mix,sat,peak,maxback,gain,initial,active,publishes,polar,old,new\n";for(auto&q:rows)out<<q;
}
