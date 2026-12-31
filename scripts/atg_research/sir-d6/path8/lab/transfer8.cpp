#include "transfer8.hpp"
using namespace wave8;
int main(int argc,char**argv){
 assert(argc==2);int mode=stoi(argv[1]);assert(mode>=0&&mode<=2);auto vec=make_unique<Codebook>();
 for(string key:{"train","select"}){
  auto a=files(key);auto mat=make_unique<Bank[]>(2);vector<string>row(a.size());
  #pragma omp parallel for schedule(static) num_threads(2)
  for(int c=0;c<2;c++){
   for(int i=c;i<int(a.size());i+=2){
    auto&m=a[i];auto src=marks::load(m);
    auto st=make_unique<Block>();vector<wave8::Index>buf;if(key=="select")buf.resize(src.size());int prior=0,count=0,first=0;
    for(size_t j=0;j<src.size();j++){
     const auto&b=src[j];assert(int(b.tu)>=prior&&b.tu);prior=b.tu;
     wave8::Index v{};st->take(b,*vec,mode,v);auto p=project(b,v);
     if(!v.source)count++;first+=b.inside();
     if(key=="train")mat[c].add(p);else buf[j]=v;
    }
    if(buf.size())p5::save5(file8(m.id,mode),buf.data(),sizeof(wave8::Index)*buf.size());
    ostringstream r;r<<setprecision(16)<<m.id<<','<<key<<','<<src.size()<<','<<count<<','<<first<<','<<st->peak<<','<<st->ops<<','<<st->solo<<'\n';row[i]=r.str();
    if(i%8==0)cerr<<m.id<<" "<<omp_get_wtime()<<'\n';
   }
  }
  if(key=="train")p5::save5("path8/work/mat"+to_string(mode)+".raw",mat.get(),sizeof(Bank)*2);
  ofstream f("path8/tables/wave"+to_string(mode)+"_"+key+".csv");
  f<<"i,part,n,initial,inner,orth,operations,axes\n";for(auto&v:row)f<<v;
 }
}
