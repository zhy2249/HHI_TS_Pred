#include "integer9.hpp"
#include "flat9.hpp"
#include "view9.hpp"
using namespace future9;
using namespace edge7;
template<class T>__attribute__((noinline)) pair<double,uint64_t> time9(T&z,const Input&x,const Extra&s,const vector<Spot>&nodes){
 timespec a,b;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&a);
 size_t i=0;uint64_t sum=0;
 for(size_t j=0;j<x.n;j++){
  auto&e=x[j];auto&q=s[j];if(q.flag&32)z.reset();
  if(i<nodes.size()&&nodes[i].at==j)z.begin(nodes[i++]);
  int r=z.query(e,q);z.commit(e.y);sum=sum*11400714819323198485ULL+r;
 }
 clock_gettime(CLOCK_THREAD_CPUTIME_ID,&b);assert(i==nodes.size());
 return {b.tv_sec-a.tv_sec+(b.tv_nsec-a.tv_nsec)*1.e-9,sum};
}
int main(){
 setup();auto a=files("select");Actors p;p.load(".");
 Joined<sparse9::Direct>d;d.filter.load(".");d.load(".",2048);
 Host9<false,false>h;Host9<true,false>l;h.boot(".");l.boot(".");
 Flat9<false,false>f;Flat9<true,false>g;f.boot(".");g.boot(".");
 int selected[]={30,34,60,64,85,88,116,119};
 const string name[]={"Proj4-generic","Proj4-direct","Flow8-generic","Flow8-direct","Flow4-generic","Flow4-direct"};
 ofstream out("path9/tables/kernel9.csv");out<<"i,cycle,order,label,n,secs,digest,ns\n"<<setprecision(15);
 for(auto&m:a)if(find(begin(selected),end(selected),m.id)!=end(selected)){
  Input x(m);Extra s(m);auto v=node5::readnode(node5::nnfile(m.id));
  uint64_t check[3]{};
  for(int i=0;i<=6;i++){
   int j=0;
   for(int t:{0,1,5,2,4,3}){
    int k=(t+i)%6;pair<double,uint64_t>q;
    switch(k){
     case 0:q=time9(p,x,s,v);break;case 1:q=time9(d,x,s,v);break;
     case 2:q=time9(h,x,s,v);break;case 3:q=time9(f,x,s,v);break;
     case 4:q=time9(l,x,s,v);break;case 5:q=time9(g,x,s,v);break;
    }
    if(check[k>>1])assert(check[k>>1]==q.second);else check[k>>1]=q.second;
    out<<m.id<<','<<i<<','<<j++<<','<<name[k]<<','<<x.n<<','<<q.first<<','<<q.second<<','<<q.first*1.e9/x.n<<'\n';
   }
  }
  out.flush();cerr<<m.id<<' '<<omp_get_wtime()<<'\n';
 }
}
