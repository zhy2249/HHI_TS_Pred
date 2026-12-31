#include "driver21.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
static string dir,indexpath;
struct Audit21{
 int n=0,changed=0,active=0,paths=0,disagree=0,write=0,different=0;
 double cost=0,first=0,ep=0,task[49]{};uint64_t digest=0;
 template<class E>int record(E&p,const Event&e,int y,int q,int f,int ref){
  double fee=price[q][y];n++;digest=digest*11400714819323198485ULL+q;
  cost+=fee;first+=f==1?fee:0;ep+=e.role==37?fee:0;task[p.t]+=fee;
  if(ref>=0)changed+=q!=ref;
  if(!p.writing){
   active++;paths+=!p.hist.ongoing;
   bool end=!(p.word.kind==1&&y&&p.hist.part<7);
   if(end)write++;
  }
  p.commit(y);return q;
 }
 void dump(ostream&o,int i,string name,int size){
  o<<i<<','<<name<<','<<n<<','<<active<<','<<paths<<','<<write<<','<<changed<<','<<disagree<<','<<different<<','<<cost<<','<<first<<','<<ep<<','<<digest<<','<<size;
  for(auto v:task)o<<','<<v;o<<'\n';
 }
};
namespace runpair{
template<class E>void evaluate(const Meta&m,const Input&x,const Extra&s,const Prepared&z,const vector<Spot>&nodes,route21::Tape&tape,const string&name,ostream&o,vector<uint16_t>&ref){
 E p;p.prepare(dir);Audit21 meter;int fr=0;size_t k=0,a=0;
 for(size_t j=0;j<x.n;j++){
  auto e=x[j];auto&v=s[j];int y=e.y;e.y^=1;
  if(v.flag&32){assert(a==z.count.at(fr));fr++;p.reset();}
  if(k<nodes.size()&&nodes[k].at==j)p.begin(nodes[k++]);
  if(e.role==37&&(v.line==4160||v.line==4648))z.v.at(a++).feed(p);
  int q=tape.predict(p,e,v,j);
  if constexpr(is_same_v<E,direct18::Wave>)ref[j]=q;
  else if constexpr(is_same_v<E,route21::Split>||is_same_v<E,route21::Share>){
   if(!p.writing&&e.role!=37&&!(p.word.kind==1&&y&&p.hist.part<7)){
    meter.disagree+=(p.secondary!=0);
    meter.different+=(p.secondary!=p.amount);
   }
  }
  assert(!p.ready&&q>=0&&q<=512);
  meter.record(p,e,y,q,fr,ref[j]);
 }
 assert(k==nodes.size()&&a==z.v.size()&&a+meter.active==x.n&&meter.paths==meter.write&&fr==m.frames);
 meter.dump(o,m.id,name,sizeof p);
}
}
int main(int argc,char**argv){
 assert(argc==3);setup();dir=argv[2];string part=argv[1];indexpath=part=="ctc"?"ctckeys/":"keys/";
 assert(part=="check"||part=="ctc");
 ifstream list("work/check.txt");Meta item;vector<Meta>a;
 while(item.next(list))a.push_back(item);
 assert(int(a.size())==(part=="ctc"?44:35));
 vector<string>out(a.size());
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];string id=to_string(m.id);id=string(3-id.size(),'0')+id;
  auto nodes=node5::readnode(dir+"/path5/work/"+(part=="ctc"?"ctc/"+id+"/node":"nodes/"+id)+"/node.data");
  Input x(m);Extra s(m);Prepared z;
  z.load12(dir+(part=="ctc"?"/path12/work/ctcsigns/":"/path12/work/signs/")+id+"/phase.bin",x,s);
  route21::Tape tape;tape.load(dir,m,x,dir+"/path16/work/"+indexpath+id);
  vector<uint16_t>base(x.n);ostringstream w;w<<setprecision(17);
  runpair::evaluate<direct18::Wave>(m,x,s,z,nodes,tape,"Wave18",w,base);
  runpair::evaluate<route21::Sum>(m,x,s,z,nodes,tape,"Sum21",w,base);
  runpair::evaluate<route21::Split>(m,x,s,z,nodes,tape,"Split21",w,base);
  runpair::evaluate<route21::Thin>(m,x,s,z,nodes,tape,"Thin21",w,base);
  runpair::evaluate<route21::Share>(m,x,s,z,nodes,tape,"Share21",w,base);
  out[j]=w.str();if(j%10==0)cerr<<j<<endl;
 }
 string r="i,label,n,active,paths,write,changed,detail,unique,cost,first,ep,digest,object";
 for(int t=0;t<49;t++)r+=",t"+to_string(t);
 r+='\n';for(auto&v:out)r+=v;
 p5::save5(dir+"/path21/tables/exposure_"+part+".csv",r.data(),r.size());
}
