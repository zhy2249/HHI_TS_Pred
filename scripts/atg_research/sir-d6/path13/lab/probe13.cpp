#include "probe13.hpp"
using namespace update13;
string run(const Meta&m){
 auto prefix=dest(m.id);
 struct stat sb;auto fp=prefix+".gram";ifstream ready(prefix+".ready");string line;
 if(ready&&getline(ready,line)&&line.size()>28&&!stat(fp.c_str(),&sb)&&size_t(sb.st_size)==sizeof(update13::Stats)*37)return line+"\n";
 auto moments=make_unique<update13::Stats[]>(37);auto mem=make_unique<update13::State[]>(1362);
 pulse11::Large p;p.prepare(".");auto node=node5::readnode(node5::nnfile(m.id));Input x(m);Extra b(m);
 size_t ptr=0,n=0;uint64_t digest=0;
 auto v=get7<Prior>(source(m.id),m.n);int hit=0,sw=0;
 for(size_t j=0;j<x.n;j++){
  auto e=x[j];auto&z=b[j];int y=e.y;e.y^=1;
  if(z.flag&32){p.reset();fill_n(mem.get(),1362,update13::State{});}
  if(ptr<node.size()&&j==node[ptr].at)p.begin(node[ptr++]);
  int q=p.query(e,z);
  digest=digest*11400714819323198485ULL+q;
  if(e.role!=37){
   auto&a=v.at(n++);assert(e.u==a.row());alignas(64)float f[64]{};
   auto&st=mem[e.c];sw+=a.u0!=a.v0||a.u1!=a.v1;hit+=st.n==0;
   st.read(f,a,e,p.record,p.row,q,p.stage,0,p.filter.shift);
   moments[e.role].add(f,q,y);st.add(a,e,p.record,p.row,q,y);
  }
  p.commit(y);
 }
 assert(ptr==node.size()&&n==v.size());
 p5::save5(fp,moments.get(),37*sizeof(update13::Stats));
 string out=to_string(m.id)+","+to_string(n)+","+to_string(digest)+","+to_string(sw)+","+to_string(hit)+"\n";
 p5::save5(prefix+".ready",out.data(),out.size());return out;
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");auto list=files(part);vector<string>out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){out[i]=run(list[i]);if(i%8==0)cerr<<i<<endl;}
 string s="i,n,digest,shifted,initial\n";for(auto&v:out)s+=v;p5::save5("path13/tables/probe_"+part+".csv",s.data(),s.size());
}
