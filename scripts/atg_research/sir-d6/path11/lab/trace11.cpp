#include "trace11.hpp"
using namespace fit11;
struct Count11{
 double cost[8]{};int n=0;
};
void trace(const Meta&m,ostream&out){
 Flat9<false,false> p;p.boot(".");
 Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));size_t n=0;
 vector<Stamp11> rec(x.n);uint64_t digest=0;double bits=0;int frames=0;Count11 c[49][2]{};
 for(size_t k=0;k<x.n;k++){
  auto e=x[k];auto&v=s[k];int y=e.y;e.y=1-y;
  if(v.flag&32){assert(!p.hist.ongoing);p.reset();frames++;}
  if(n<nodes.size()&&nodes[n].at==k)p.begin(nodes[n++]);
  int q=p.query(e,v);digest=digest*11400714819323198485ULL+q;bits+=price[q][y];
  auto&d=rec[k];d.row=q;d.mid=p.word.pass()?512:p.row;
  int b=e.role==37?512:e.u,r=e.role==37?512:e.r;
  auto&t=c[p.t][frames>1];t.n++;
  int u[8]={b,r,512,512,512,512,d.mid,q};
  if(!p.word.pass()){
   d.local=p.stage;d.adjust=p.last.step-p.stage;d.path=p.filter.shift;d.edge=p.edge.read(p.t,p.map);
   int a=d.local+d.adjust;
   u[2]=code3(r,d.local);u[3]=code3(r,a);u[4]=code3(r,a+d.path);u[5]=code3(r,a+d.edge);
   assert(u[6]==code3(r,a+d.path+d.edge));
  }
  for(int j=0;j<8;j++)t.cost[j]+=price[u[j]][y];
  p.commit(y);
 }
 assert(n==nodes.size()&&m.frames==frames&&!p.hist.ongoing);
 p5::save5(cache11(m.id),rec.data(),rec.size()*sizeof(Stamp11));
 for(int t=0;t<49;t++)for(int j=0;j<2;j++){
  auto&f=c[t][j];out<<m.id<<','<<t<<','<<j<<','<<f.n;
  for(double d:f.cost)out<<','<<d;out<<','<<digest<<','<<bits<<'\n';
 }
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");auto list=files(part);
 vector<string> rows(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){ostringstream s;s<<setprecision(16);trace(list[i],s);rows[i]=s.str();if(i%10==0)cerr<<i<<endl;}
 string out="i,task,after,n,base,start,short,bank,path,edge,mix,final,digest,cost\n";
 for(auto&v:rows)out+=v;
 p5::save5("path11/tables/trace_"+part+".csv",out.data(),out.size());
}
