#include "pool13.hpp"
#include "filter13.hpp"
using namespace pool13;
using namespace filter13;
struct Bucket{
 double g=0,s=0,begin=0;int changed=0,limit=0,total=0;
};
template<int Id>void test(const vector<Sample>&seq,const Meta&m,const vector<float>&weights,ostream&out){
 auto q=make_unique<Filter13<Id>>();Bucket w;uint64_t hash=0;int roles=0;
 for(int j=0;j<37;j++)for(int k=0;k<48;k++)q->bank[j].w[k]=int16_t(clamp(lround(weights[(Id*37+j)*48+k]*4096.),-32767L,32767L));
 for(auto r:seq){
  if(r.c==65535){q->reset();continue;}
  auto&head=q->buf.head[r.c];
  roles+=head.n&&head.target!=r.t;
  Item13 v{r.u,r.m,r.v,r.b,r.q,r.tick,r.phase,fix3::scaleof(r.u),r.t,r.st};
  int p=q->query(v,r.c);
  double d=price[r.q][r.y]-price[p][r.y];double shift=q->delta/16384.;
  w.g+=d;w.s+=(shift*r.y-log1p(prob4(r.q)*expm1(shift)))/M_LN2;w.begin+=head.n<16?d:0;
  w.changed+=p!=r.q;w.limit+=abs(q->delta)==12288;w.total++;
  hash=hash*11400714819323198485ULL+p;q->commit(r.y);
 }
 assert(w.total==m.n);
 out<<m.id<<','<<Id<<','<<roles<<','<<w.g*100/m.bits<<','<<w.s*100/m.bits<<','<<w.begin*100/m.bits<<','<<w.changed<<','<<w.limit<<','<<hash<<','<<sizeof(q->buf)<<'\n';
}
int main(){
 setup();auto a=files("select");vector<string>txt(a.size());auto w=get7<float>("path13/work/pool.weights",26*37*48);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];vector<Sample>v;v.reserve(m.n+m.frames);
  Input13 reader;int prior=0;
  reader.apply(m,[&](auto&z,bool first){if(prior!=reader.frames){prior=reader.frames;Sample b{};b.c=65535;v.push_back(b);}v.push_back(z);});
  ostringstream o;o<<setprecision(13);
  #define P(k) test<k>(v,m,w,o)
  P(1);P(3);P(5);P(8);P(9);P(11);P(12);P(13);P(15);P(16);P(17);P(19);P(21);P(23);P(24);P(25);
  txt[j]=o.str();cerr<<m.id<<endl;
 }
 string s="i,id,switches,exact,smooth,few,changed,limit,hash,storage\n";for(auto&l:txt)s+=l;
 p5::save5("path13/tables/test.csv",s.data(),s.size());
}
