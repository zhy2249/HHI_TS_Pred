#include "law21.hpp"
#include "driver21.hpp"
using namespace try21;
namespace phase22{
struct Scan:route21::Split{
 const int16_t*sg;int n=0;
 int query(Event e,const Side&s){secondary=sg[n++];return route21::Split::query(e,s);}
};
struct Layer{
 Measure c[4];int n=0,ep=0;int tid=0,zero=0,lead=0,lo=99,hi=0;double qp=0;
 void add(Scan&u,const Event&e,const Side&s,int y,int f,int q){
  if(!s.layer){++zero;if(!tid)++lead;}
  else{assert(!tid||tid==s.layer);tid=s.layer;}
  int values[4]={e.role==37?512:e.u,e.role==37?512:e.r,u.writing?q:u.record,q};
  for(int j=0;j<4;j++)c[j].post(values[j],y,f==1,e.role==37);
  n++;ep+=e.role==37;
  if(e.role!=37){int k=e.extra.quality&31;lo=min(lo,k);hi=max(hi,k);qp+=k;}
 }
};
void run(string part){
 auto set=files(part);vector<string>doc(set.size());
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int k=0;k<int(set.size());k++){
  auto&m=set[k];Source d(m,part);Scan p;p.prepare(".");p.sg=d.signedSum.data();vector<Layer>vv(m.frames);
  auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int f,int q,int y){
   vv.at(f-1).add(u,e,s,y,f,q);
  });
  ostringstream s;s<<setprecision(17);
  for(int f=0;f<m.frames;f++){
   Layer&w=vv[f];assert(w.n>w.ep&&w.tid>=0);
   s<<m.id<<','<<f+1<<','<<w.tid<<','<<w.zero<<','<<w.lead<<','<<w.n<<','<<w.ep<<','<<w.lo<<','<<w.hi<<','<<w.qp/(w.n-w.ep);
   for(auto&v:w.c){v.flush();s<<','<<v.cost<<','<<v.total;}
   s<<','<<h<<'\n';
  }
  doc[k]=s.str();
  #pragma omp critical
  cout<<part<<" "<<m.id<<endl;
 }
 string a="i,frame,tid,zeros,prefix,events,bypass,qmin,qmax,qkey,current,currentBits,prior,priorBits,before,beforeBits,split,splitBits,digest\n";
 for(auto&s:doc)a+=s;
 p5::save5("path22/tables/frames_"+part+".csv",a.data(),a.size());
}
}
int main(int argc,char**argv){setup();for(int j=1;j<argc;j++)phase22::run(argv[j]);}
