#include "path.hpp"
using namespace p5;
int main(){
 setup();auto v=files("check");vector<string>rows(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t l=0;l<v.size();l++){
  auto&m=v[l];a4x::Walker<false> ref;ref.load("path3/work");
  Input a(m);Extra s(m);vector<uint16_t>q(a.n);
  uint64_t h=0;
  for(size_t i=0;i<a.n;i++){
   auto&e=a[i];if(s[i].flag&32)ref.reset();
   q[i]=ref.query(e,s[i]);ref.commit(e.y);h=h*11400714819323198485ULL+q[i];
  }
  save5(path5(m.id),q.data(),q.size()*2);
  rows[l]=to_string(m.id)+","+to_string(a.n)+","+to_string(h)+"\n";
 }
 store5("reprice","i,n,digest",rows);
}
