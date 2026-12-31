#include "word.hpp"
using namespace d6;
template<bool Small>void charge(int mode,ostream&out){
 Path<Small> p;p.make(mode);
 auto v=files("select");vector<string>res(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t k=0;k<v.size();k++){
  auto&m=v[k];Input x(m);Extra w(m);auto old=stream(m);auto nodes=readnode(nnfile(m.id));
  Path<Small> a=p;size_t j=0;int n[38]{},writes[38]{},changes[38]{};double gain[38]{},total[38]{},base[38]{};
  uint64_t digest=0;
  for(size_t i=0;i<x.n;i++){
   auto e=x[i];auto&s=w[i];if(s.flag&32)a.reset();if(j<nodes.size()&&nodes[j].at==i)a.begin(nodes[j++]);
   int y=e.y;e.y^=1;int task=e.role;
   int q=a.next(e,s);
   writes[task]+=a.update(y);a.commit(y);
   changes[task]+=q!=old[i].q;n[task]++;
   gain[task]+=price[old[i].q][y]-price[q][y];total[task]+=price[old[i].u][y]-price[q][y];base[task]+=price[old[i].m][y]-price[q][y];
   digest=digest*11400714819323198485ULL+q;
  }
  assert(j==nodes.size());
  ostringstream t;t<<setprecision(16);
  for(int h=0;h<38;h++)t<<m.id<<','<<mode<<','<<(Small?4:8)<<','<<h<<','<<n[h]<<','<<writes[h]<<','<<changes[h]<<','<<gain[h]<<','<<total[h]<<','<<base[h]<<','<<digest<<'\n';
  res[k]=t.str();
 }
 for(auto&l:res)out<<l;
 out.flush();cerr<<mode<<' '<<Small<<'\n';
}
int main(){
 setup();ofstream out("path6/tables/word_select.csv");out<<"i,mode,width,task,n,writes,changed,gain,total,vs567,digest\n";
 for(int m=0;m<6;m++){charge<false>(m,out);charge<true>(m,out);}
}
