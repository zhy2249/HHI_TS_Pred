#include "modal10.hpp"
using namespace mode10;
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 auto ms=files(part);vector<vector<Row10>> row(nt);
 for(auto&m:ms){
  pick10(m,1,part=="train"?380000:0,[&](auto&r){
    for(int j=0;j<nf;j++)assert(r.f[j]<64);row[r.tag].push_back(r);
  });
 }
 for(int g=0;g<nt;g++)if(!row[g].empty()){
  p5::save5("path10/work/"+part+to_string(g)+".vec",row[g].data(),row[g].size()*sizeof(Row10));cerr<<g<<' '<<row[g].size()<<'\n';
 }
}
