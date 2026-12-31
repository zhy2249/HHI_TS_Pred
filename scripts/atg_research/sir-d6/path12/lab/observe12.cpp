#include "observe12.hpp"
using namespace study12;
string run(const Meta&m){
 string name=dest(m.id);ifstream ready(name+".good");
 if(ready){string s;assert(getline(ready,s)&&s.size()>30);struct stat info;assert(!stat((name+".event").c_str(),&info)&&size_t(info.st_size)==(m.n+m.ep)*sizeof(Charged));return s+"\n";}
 pulse11::Large p;p.prepare(".");
 Input x(m);Extra side(m);auto nodes=node5::readnode(node5::nnfile(m.id));
 vector<Charged> a(x.n);size_t n=0;int frames=0;uint64_t dig=0,inn=0;double cost=0;
 for(size_t j=0;j<x.n;j++){
  auto e=x[j];auto&z=side[j];int y=e.y;e.y^=1;
  if(z.flag&32){p.reset();frames++;}
  if(n<nodes.size()&&nodes[n].at==j)p.begin(nodes[n++]);
  int r=p.query(e,z);auto&q=a[j];q.c=e.c;q.u=e.role==37?512:e.u;q.m=e.role==37?512:e.r;q.v=p.word.pass()?512:p.row;q.b=p.record;q.r=r;
  q.start=!!(z.flag&32);q.task=p.t;q.y=y;q.slot=(e.role!=37&&e.phase!=8)?z.val[17]:255;
  dig=dig*11400714819323198485ULL+r;inn=inn*11400714819323198485ULL+q.b;cost+=price[r][y];
  assert(q.c<=1362&&q.task<49&&(q.c==1362)==(q.task>=37));p.commit(y);
 }
 assert(n==nodes.size()&&frames==m.frames&&!p.hist.ongoing);
 p5::save5(name+".event",a.data(),sizeof(Charged)*x.n);
 ostringstream s;s<<setprecision(16)<<m.id<<','<<x.n<<','<<frames<<','<<dig<<','<<inn<<','<<cost<<'\n';
 auto b=s.str();p5::save5(name+".good",b.data(),b.size());return b;
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");auto list=files(part);
 vector<string>rows(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<int(list.size());k++){rows[k]=run(list[k]);if(k%8==0)cerr<<k<<endl;}
 string b="i,n,frames,digest,inner,cost\n";for(auto&s:rows)b+=s;
 p5::save5("path12/tables/input_"+part+".csv",b.data(),b.size());
}
