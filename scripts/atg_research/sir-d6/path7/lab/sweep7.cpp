#include "fusion7.hpp"
#include "links7.hpp"
using namespace path7;
using namespace edge7;
template<int M,int Rule=0,bool Feedback=true,bool Direct=false,bool S=true>
void measure(const vector<Meta>&v,const string&tag,ostream&out){
 vector<string>rows(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t i=0;i<v.size();i++){
  auto&m=v[i];Input x(m);Extra side(m);auto marks=node5::readnode(node5::nnfile(m.id));
  Fusion<M,Rule,Feedback,Direct,S> a;
  int width=0;for(auto&s:marks)width=max(width,int(s.x+s.w)<<s.channel);
  a.load(".",width);auto spec=get7<Sym>(dir7(m.id)+".sym",x.n);
  size_t b=0;double gain=0;int changed=0,peak=0;uint64_t hash=0;int ep=0,converted=0;int cache=0;
  int sticky=-1;double charge=0;
  for(size_t j=0;j<x.n;j++){
   auto e=x[j];int y=e.y;e.y^=1;auto&t=side[j];
   if(t.flag&32)a.reset();
   if(b<marks.size()&&j==marks[b].at)a.begin(marks[b++]);
   int q=a.query(e,t);assert(spec[j].y==y&&a.t==spec[j].tag);
   if(M==0)assert(q==spec[j].r);
   changed+=q!=spec[j].r;
   gain+=price[spec[j].r][y]-price[q][y];charge+=price[q][y];
   hash=hash*11400714819323198485ULL+q;
   ep+=e.role==37;converted+=e.role==37&&q!=512;cache+=a.edge.pos.w&&!a.edge.count[a.t];
   a.commit(y);peak=max(peak,int(a.edge.count[a.t]));
   sticky=max(sticky,abs(a.edge.sum[a.t]));
  }
  assert(b==marks.size());
  ostringstream l;l<<setprecision(16);
  l<<m.id<<','<<tag<<','<<x.n<<','<<gain<<','<<changed<<','<<ep<<','<<converted<<','<<peak<<','<<sticky<<','<<cache<<','<<width<<','<<sizeof(a)<<','<<charge<<','<<hash<<'\n';
  rows[i]=l.str();
 }
 for(auto&z:rows)out<<z;
 out.flush();cerr<<tag<<' '<<omp_get_wtime()<<'\n';
}
int main(){
 setup();auto v=files("select");ofstream f("path7/tables/fusion7.csv");
 f<<"i,model,n,saved,change,ep,converted,peak,maxSum,readouts,width,object,cost,digest\n";
 measure<0>(v,"identity",f);
 measure<1,0,false,true>(v,"count",f);
 measure<1,0,true,true>(v,"chain",f);
 measure<1,0,true,false>(v,"bypass",f);
 measure<2,0,true,true>(v,"single",f);
 measure<2,0,true,false>(v,"one",f);
 measure<2,1,true,false>(v,"abs",f);
 measure<2,2,true,false>(v,"raw",f);
 measure<2,0,true,false,false>(v,"nostate",f);
}
