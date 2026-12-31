#include "lag.hpp"
using namespace d6;
int main(int argc,char**argv){
 assert(argc==2);string tag=argv[1];assert(tag=="train"||tag=="select");
 auto list=files(tag);vector<string>result(list.size());
 #pragma omp parallel for num_threads(3) schedule(dynamic)
 for(size_t l=0;l<list.size();l++){
  auto&m=list[l];auto seq=stream(m);ostringstream out;out<<setprecision(14);
  for(int z=0;z<bankcount;z++){
   auto a=clocks[z];float rate=ldexpf(1.f,-a.bits);
   Trace bank[1424];Gram mat[38]{};
   for(auto&r:seq){
    if(r.flags&32)fill_n(bank,1424,Trace{});
    if(r.kind==3)continue;
    int tag=index(r,a.group);assert(tag>=0&&tag<1424);auto&b=bank[tag];
    float p=prob4(r.u),q=prob4(r.q),s=prob4(r.m);float x[ND];
    b.build(x,p,q,s,rate);
    mat[r.task].add(x,r.y-q,q*(1.-q));
    b.add(r.y,p,q,s,rate);
   }
   for(int i=0;i<38;i++){
    auto&b=mat[i];out<<m.id<<','<<z<<','<<a.group<<','<<a.bits<<','<<i<<','<<b.n;
    for(int j=0;j<ND;j++)out<<','<<b.g[j];
    for(int j=0;j<ND;j++)for(int t=0;t<=j;t++)out<<','<<b.h[j][t];
    out<<'\n';
   }
  }
  result[l]=out.str();if(l%10==0)cerr<<tag<<" "<<l<<endl;
 }
 string h="i,bank,group,clock,task,n";
 for(int j=0;j<ND;j++)h+=",g"+to_string(j);
 for(int j=0;j<ND;j++)for(int k=0;k<=j;k++)h+=",h"+to_string(j)+to_string(k);
 report6("lag_"+tag,h,result);
}
