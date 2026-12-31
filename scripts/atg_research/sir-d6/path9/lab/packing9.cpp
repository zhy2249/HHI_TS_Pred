#include "integer9.hpp"
#include "view9.hpp"
using namespace future9;
using namespace edge7;
template<class Code>void test(const string&label,const Input&x,const Extra&side,const vector<Spot>&nodes,const Meta&m,const vector<int>&control,ostream&out){
 Code t;t.boot(".");int loc=0,changed=0;double cost=0,bit=0,b[3]{};
 uint64_t hash=0;int active=0,peak=0;
 for(size_t i=0;i<x.n;i++){
  auto e=x[i];int y=e.y;e.y^=1;auto&z=side[i];if(z.flag&32)t.reset();
  if(loc<int(nodes.size())&&nodes[loc].at==i)t.begin(nodes[loc++]);
  int r=t.query(e,z);t.commit(y);
  double d=price[control[i]][y]-price[r][y];cost+=price[r][y];bit+=d;
  if(!t.word.pass()){b[t.word.kind]+=d;active++;}
  hash=hash*11400714819323198485ULL+r;changed+=r!=control[i];
 }
 assert(loc==int(nodes.size())&&!t.hist.ongoing);
 out<<m.id<<','<<label<<','<<x.n<<','<<cost<<','<<bit<<','<<b[0]<<','<<b[1]<<','<<b[2]<<','<<changed<<','<<hash<<','<<sizeof t<<','<<sizeof t.net<<'\n';
}
int main(){
 setup();auto v=files("select");vector<string>rows(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t j=0;j<v.size();j++){
  auto&m=v[j];Input x(m);Extra s(m);auto a=node5::readnode(node5::nnfile(m.id));vector<int>ref(x.n);int loc=0;
  Actors r;r.load(".");for(size_t i=0;i<x.n;i++){
   if(s[i].flag&32)r.reset();if(loc<int(a.size())&&a[loc].at==i)r.begin(a[loc++]);
   ref[i]=r.query(x[i],s[i]);r.commit(x[i].y);
  }
  ostringstream o;o<<setprecision(16);
  test<Host9<false,false>>("F80P4",x,s,a,m,ref,o);
  test<Host9<false,true>>("F81P4",x,s,a,m,ref,o);
  test<Host9<true,false>>("F40P4",x,s,a,m,ref,o);
  test<Host9<true,true>>("F41P4",x,s,a,m,ref,o);
  test<Host9<false,false,false>>("F80P1",x,s,a,m,ref,o);
  test<Host9<true,false,false>>("F40P1",x,s,a,m,ref,o);
  test<Host9<true,true,false>>("F41P1",x,s,a,m,ref,o);
  rows[j]=o.str();if(j%4==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream o("path9/tables/packed_test.csv");
 o<<"i,model,n,cost,bits,control,coeff,ep,change,hash,object,fixed\n";
 for(auto&q:rows)o<<q;
}
