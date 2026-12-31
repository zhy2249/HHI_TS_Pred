#include "adapt11.hpp"
using namespace mix11;
struct Choice11{int k=34,power=16,block=3,map=1;};
vector<Choice11> select11(int off){
 vector<Choice11>v{{34,16,0},{34,16,3}};
 if(off<2){
  for(int k:{2,5,13,22,26,31,33,35})v.push_back({k,16,3,1});
  for(int k:{0,2})v.push_back({34,16,3,k});
  for(int b:{1,2,4})v.push_back({34,16,b,1});
  for(int a:{12,20})v.push_back({34,a,3,1});
 }
 return v;
}
void test11(const Meta&m,int off,const vector<Choice11>&l,ostream&out){
 auto trial=make_unique<Tuner11[]>(l.size());
 for(size_t i=0;i<l.size();i++)trial[i].load(off,l[i].k,l[i].power,l[i].block,l[i].map);
 Model11 p;p.boot(".");p.ablation=off;size_t n=0;
 Input x(m);Extra side(m);auto old=baseline(m.id,x.n);auto nodes=node5::readnode(node5::nnfile(m.id));
 for(size_t j=0;j<x.n;j++){
  const Side&z=side[j];auto e=x[j];int truth=e.y;e.y^=1;
  if(z.flag&32){p.reset();for(size_t k=0;k<l.size();k++)trial[k].reset();}
  if(n<nodes.size()&&nodes[n].at==j)p.begin(nodes[n++]);
  int q=p.query(e,z);if(!off)assert(q==old[j].row);
  if(!p.word.pass()){
   Features11 f;f.make(p,e,q);
   for(size_t k=0;k<l.size();k++)trial[k].eval(p.t,f,truth,q,old[j].row,p.word.kind);
  }
  p.commit(truth);
 }
 assert(n==nodes.size()&&!p.hist.ongoing);
 for(size_t k=0;k<l.size();k++){
  auto&v=trial[k];
  out<<m.id<<','<<off<<','<<k<<','<<l[k].k<<','<<l[k].power<<','<<l[k].block<<','<<l[k].map<<','<<v.n<<','<<v.changed<<','<<v.digest;
  for(double x:v.part)out<<','<<x*100/m.bits;
  out<<','<<v.loss*100/m.bits<<'\n';
 }
}
int main(int argc,char**argv){
 setup();assert(argc>=2);auto list=files("select");
 for(int k=1;k<argc;k++){
  int off=stoi(argv[k]);auto ids=select11(off);vector<string>z(list.size());
  #pragma omp parallel for num_threads(2) schedule(dynamic)
  for(int j=0;j<int(list.size());j++){
   ostringstream w;w<<setprecision(13);test11(list[j],off,ids,w);z[j]=w.str();
   if(j%4==0)cerr<<off<<' '<<j<<' '<<omp_get_wtime()<<endl;
  }
  string text="i,off,z,id,power,block,map,n,changed,hash,regular,level,ep,total\n";for(auto&s:z)text+=s;
  p5::save5("path11/tables/digital"+to_string(off)+".csv",text.data(),text.size());
 }
}
