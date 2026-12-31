#include "observe12.hpp"
#include "phase12.hpp"
using namespace study12;using namespace spectral12;
void verify(const Meta&m,ostream&res){
 auto a=data12(m);auto b=charged(m);size_t z=0;int ntu=0,groups=0,ones=0,more=0,in=0,ready=0,last=0;
 uint64_t hash=0;Window12 s{};
 for(auto&q:b){
  if(q.task!=37&&q.task!=38)continue;
  assert(z<a.size());auto&t=a[z++];
  assert(q.y==t.sign()&&t.inside()==(q.task==38)&&q.r==512&&q.b==512&&q.u==512);
  if(t.tu!=s.id){assert(s.id<int(t.tu)&&t.first()&&!last);ntu++;s.reset(t.tu);}
  assert(t.count()-t.position()>0&&t.position()==last);
  last=(last+1)%t.count();groups+=t.first();ones+=t.count()==1;more+=t.a()>1;in+=t.inside();ready+=s.n>=8;
  hash=hash*11400714819323198485ULL+t.sign()+1;s.commit(t);
 }
 assert(z==a.size()&&!last);
 res<<m.id<<','<<z<<','<<ntu<<','<<groups<<','<<ones<<','<<more<<','<<in<<','<<ready<<','<<hash<<'\n';
}
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");auto list=files(part);
 vector<string>text(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){ostringstream r;verify(list[i],r);text[i]=r.str();}
 string s="i,n,tu,groups,single,multi,inside,ready,order\n";for(auto&w:text)s+=w;
 p5::save5("path12/tables/direct_"+part+".csv",s.data(),s.size());
}
