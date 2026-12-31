#include "probe13.hpp"
using namespace update13;
struct Cost13{
 double charge[3]{},smooth=0,dx=0;int n=0,flips=0;
 void add(double s,int raw,int y,int kind){
  double p=prob4(raw);
  double a=clamp(s,-.75,.75);n++;flips+=a!=s;
  double d=(y*a-log1p(p*expm1(a)))/M_LN2;
  int q=clamp(int(512./(1+exp(-prior[raw]-a))),0,511);
  charge[kind]+=price[raw][y]-price[q][y];
  smooth+=d;
  dx+=abs(double(q-raw));
 }
};
int main(int argc,char**argv){
 setup();assert(argc==2);
 string part=argv[1];assert(part=="select"||part=="train");
 auto W=get7<float>("path13/work/trial.weights",68*37*64);auto list=files(part);vector<string>lines(list.size());
 vector<int>ids{9,13,17,21,25,29,33,37,39,41,45,49,53,57,61,65,67};
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];auto mem=make_unique<update13::State[]>(1362);pulse11::Large p;p.prepare(".");auto node=node5::readnode(node5::nnfile(m.id));Input x(m);Extra b(m);
  size_t ptr=0,n=0;uint64_t digest=0;auto v=get7<Prior>(source(m.id),m.n);vector<Cost13>pay(ids.size());
  for(size_t j=0;j<x.n;j++){
   auto e=x[j];auto&z=b[j];int y=e.y;e.y^=1;
   if(z.flag&32){p.reset();fill_n(mem.get(),1362,update13::State{});}
   if(ptr<node.size()&&j==node[ptr].at)p.begin(node[ptr++]);
   int q=p.query(e,z);digest=digest*11400714819323198485ULL+q;
   if(e.role!=37){
    auto&a=v.at(n++);assert(e.u==a.row());alignas(64)float f[64]{};
    auto&st=mem[e.c];st.read(f,a,e,p.record,p.row,q,p.stage,0,p.filter.shift);
    for(size_t k=0;k<ids.size();k++){
     auto row=W.data()+(ids[k]*37+e.role)*64;float d=0;
     #pragma omp simd reduction(+:d)
     for(int l=0;l<64;l++)d+=row[l]*f[l];
     pay[k].add(d,q,y,!st.n?0:st.n<16?1:2);
    }
    st.add(a,e,p.record,p.row,q,y);
   }
   p.commit(y);
  }
  assert(ptr==node.size()&&n==v.size());
  ostringstream o;o<<setprecision(13);int j=0;
  for(auto&c:pay){o<<m.id<<','<<ids[j++]<<','<<digest<<','<<c.n<<','<<c.flips<<','<<c.dx/c.n;
   double g=0;for(auto d:c.charge){o<<','<<d*100/m.bits;g+=d;}o<<','<<g*100/m.bits<<','<<c.smooth*100/m.bits<<'\n';}
  lines[i]=o.str();if(i%6==0)cerr<<i<<endl;
 }
 string s="i,id,digest,n,clip,distance,first,few,later,net,smooth\n";for(auto&v:lines)s+=v;
 p5::save5("path13/tables/diagnose_"+part+".csv",s.data(),s.size());
}
