#include "law21.hpp"
#include "driver21.hpp"
using namespace try21;
using namespace forecast11;
namespace eval22 {
constexpr int K=8;
const char*arms[K]={"CurrentRow","Prior","Before","Round","Fixed","Online","Split21","Hold"};
struct Scan:route21::Split{
 const int16_t*signs;size_t n=0;
 gate18::Bank17<2,4> online,hold;
 void init(const Source&d){prepare(".");signs=d.signedSum.data();online=adapt;hold=adapt;}
 void reset(){route21::Split::reset();online.reset();hold.reset();}
 int query(const Event&e,const Side&s){
  secondary=signs[n++];
  return route21::Split::query(e,s);
 }
 void commit(int y){
  if(!writing){online.observe(t,y);hold.observe(t,y);}
  route21::Split::commit(y);
 }
 static inline int sum(__m256i a,__m256i b){
  auto u=_mm256_madd_epi16(a,b);
  auto v=_mm_add_epi32(_mm256_castsi256_si128(u),_mm256_extracti128_si256(u,1));
  v=_mm_add_epi32(v,_mm_srli_si128(v,8));
  return _mm_cvtsi128_si32(_mm_add_epi32(v,_mm_srli_si128(v,4)));
 }
 void priceRows(int r,const Event&e,int (&res)[K]){
  res[0]=role==37?512:e.u;
  res[1]=role==37?512:e.r;
  if(writing){fill(res+2,res+K,r);return;}
  res[2]=record;auto emit=[&](int fixed,int move){
   int step=clamp(up11(fixed+move,8)+((residue+32)>>6),-4096,4096);
   return project11(record,step);
  };
  int k=stage,orig=role==37?0:fix3::scaleof(e.u),inc=edge.read(t,map);
  auto a=_mm_setr_epi16(32,orig*2,correction*8,(8*k+(k>0)-(k<0))/3,16*filter.shift/3,(role==37?0:amount)+4*k,inc*8,8*(record-row));
  auto sig=clamp96(_mm256_zextsi128_si256(a));
  int fixed=sum(sig,_mm256_zextsi128_si256(slot().weights()))*(1<<(6+(token>>13)));
  int j=adapt.group(t);
  online.features=adapt.features;hold.features=adapt.features;
  int move=sum(adapt.features,adapt.memory[j].beta.load());
  res[3]=emit(0,0);
  res[4]=emit(fixed,0);
  res[5]=online.pending=emit(0,sum(online.features,online.memory[j].beta.load()));
  res[6]=emit(fixed,move);assert(r==res[6]);
  res[7]=emit(fixed,sum(hold.features,hold.memory[j].beta.load()));
  hold.pending=res[4];
 }
};
struct Pay{
 double loss[K]{};
 int events=0,changed[K]{};
 void add(const int (&v)[K],int y){
  events++;
  for(int j=0;j<K;j++){loss[j]+=price[v[j]][y];changed[j]+=v[j]!=v[6];}
 }
};
void run(string part){
 const auto files0=files(part);vector<string>cards(files0.size()),actions(files0.size());
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int k=0;k<int(files0.size());k++){
  auto&m=files0[k];Source d(m,part);Scan all;all.init(d);
  int f=0;Measure w[K];Pay pay[49];
  auto h=d.visit(all,[&](auto&u,const Event&e,const Side&s,int fr,int r,int y){
   if(f!=fr){if(f)for(auto&a:w)a.flush();f=fr;}
   int rows[K];all.priceRows(r,e,rows);
   for(int i=0;i<K;i++)w[i].post(rows[i],y,fr==1,e.role==37);
   pay[all.t].add(rows,y);
  });
  assert(h==w[6].digest&&all.n==d.x.n&&f==m.frames);
  ostringstream o,p;o<<setprecision(17);p<<setprecision(17);
  for(int i=0;i<K;i++){
   auto&v=w[i];v.flush();
   o<<m.id<<','<<m.cfg<<','<<m.bits<<','<<arms[i]<<','<<v.cost<<','<<v.first<<','<<v.ep<<','<<v.total<<','<<v.digest<<'\n';
  }
  for(int j=0;j<49;j++){
   const auto&x=pay[j];p<<m.id<<','<<j<<','<<x.events;
   for(int i=0;i<K;i++)p<<','<<x.loss[i]<<','<<x.changed[i];p<<'\n';
  }
  cards[k]=o.str();actions[k]=p.str();
  #pragma omp critical
  cout<<part<<" "<<m.id<<" "<<h<<endl;
 }
 string a="i,cfg,bits,name,cost,first,bypass,payload,digest\n",b="i,t,n";
 for(auto v:arms)b+=","+string(v)+","+string(v)+"_delta";b+="\n";
 for(auto&s:cards)a+=s;
 for(auto&s:actions)b+=s;
 auto save=[&](string k,string&v){p5::save5("path22/tables/"+k+"_"+part+".csv",v.data(),v.size());};
 save("outlet",a);save("roles",b);
}
}
int main(int argc,char **argv){
 setup();for(int i=1;i<argc;i++)eval22::run(argv[i]);
}
