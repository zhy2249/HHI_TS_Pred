#include "geom25.hpp"
namespace geo25{
void run(string part){
 auto list=files(part);vector<string>meta(list.size());
 auto a=make_unique<Target[]>(16);
 double begin=omp_get_wtime();
 #pragma omp parallel for schedule(static,1)num_threads(2)
 for(int j=0;j<int(list.size());j++){
  auto&m=list[j];Source d(m,part);Full p;p.init(d);
  auto z=make_unique<Buffer[]>(8);
  auto*r=a.get()+8*omp_get_thread_num();Fold stats;int n=0;
  auto h=d.visit(p,[&](Full&u,const Event&e,const Side&s,int frame,int q,int y){
   if(which(e)<0)return;
   stats.build(u,e,s);int k=s.val[12];
   z[k].add(stats,(q+.5)/512,prior[q]-prior[e.u],y,r[k]);n++;
  });
  for(int k=0;k<8;k++)z[k].flush(r[k]);
  ostringstream out;out<<m.id<<','<<n<<','<<h<<'\n';meta[j]=out.str();
  if(j%7==0)cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-begin<<endl;
 }
 vector<double>t(sizeof(Target)),v(sizeof(Target));
 memcpy(t.data(),a.get(),8*sizeof(Target));memcpy(v.data(),a.get()+8,8*sizeof(Target));
 for(size_t j=0;j<t.size();j++)t[j]+=v[j];
 string text="i,n,digest\n";for(auto&s:meta)text+=s;
 store25("geom_"+part,text);p5::save5("path25/work/"+part+".geo",t.data(),t.size()*8);
}
}
int main(int argc,char**argv){setup();for(int j=1;j<argc;j++)geo25::run(argv[j]);}
