#include "clock17.hpp"
using namespace studio17;
struct Measure{
 int v=510;long long n=0,total=0;double cost=0,first=0,ep=0;uint64_t digest=0;
 inline void flush(){total+=((n+16)>>3)*8;n=0;v=510;}
 inline void post(int q,int y,bool init,bool bypass){
  digest=digest*11400714819323198485ULL+q;double w=price[q][y];cost+=w;if(init)first+=w;if(bypass)ep+=w;
  if(q==512){n++;return;}
  int l=1+((v*min(q,511-q))>>9),z;
  if((q>>8)==y){v-=l;z=v<256;}else{v=l;z=min(6,8-(31-__builtin_clz(unsigned(v))));}
  n+=z;v<<=z;
 }
};
struct Slot{int16_t ix[16],coef[2][16];};
struct Policy{
 int16_t rho[49][2][16]{};
 Slot p[49];
 int k,speed,closure,gain;
 void load(ifstream&v){
  v.read((char*)p,sizeof p);v.read((char*)rho,sizeof rho);
  assert(v);
 }
};
struct Sim{
 Measure sink;forecast11::Channels11 ch[49]{};unsigned seen[49]{};int limit=0;
 void reset(){std::memset(ch,0,sizeof ch);std::fill_n(seen,49,0);}
 void step(const Policy&w,const int16_t*f,int t,int y,bool ep,bool init,int stat,int q,int ref){
  auto&h=ch[t];auto&u=w.p[t];alignas(32)int16_t input[16];
  for(int i=0;i<16;i++)input[i]=f[u.ix[i]];
  __m256i v=_mm256_load_si256((const __m256i*)input);
  int move=forecast11::sum11(_mm256_madd_epi16(v,h.beta.load()));
  int z=(stat+move+128)>>8;limit+=abs(z)>4096;
  int r=forecast11::project11(ref,clamp(z,-4096,4096));sink.post(r,y,init,ep);
  int d=r==512?512:2*r+1;
  auto c=_mm256_mulhrs_epi16(_mm256_slli_epi16(v,2),_mm256_set1_epi16(int16_t(32*(1024*y-d))));
  __m256i s=_mm256_add_epi16(c,h.queue.load());
  if(++seen[t]!=4){h.queue.set(s);return;}
  seen[t]=0;h.queue.set(_mm256_setzero_si256());
  auto fast=h.high.load(),slow=h.low.load();
  auto l=_mm256_loadu_si256((const __m256i*)w.rho[t][0]),l2=_mm256_loadu_si256((const __m256i*)w.rho[t][1]);
  fast=_mm256_adds_epi16(_mm256_sub_epi16(fast,_mm256_mulhrs_epi16(fast,l)),s);
  slow=_mm256_adds_epi16(_mm256_sub_epi16(slow,_mm256_mulhrs_epi16(slow,l2)),s);
  h.high.set(fast);h.low.set(slow);
  auto A=_mm256_loadu_si256((const __m256i*)u.coef[0]),B=_mm256_loadu_si256((const __m256i*)u.coef[1]);
  auto m=_mm256_madd_epi16(_mm256_unpacklo_epi16(fast,slow),_mm256_unpacklo_epi16(A,B));
  auto n=_mm256_madd_epi16(_mm256_unpackhi_epi16(fast,slow),_mm256_unpackhi_epi16(A,B));
  auto rd=[](__m256i x){return _mm256_srai_epi32(_mm256_add_epi32(x,_mm256_set1_epi32(256)),9);};
  h.beta.set(_mm256_packs_epi32(rd(m),rd(n)));
 }
};
template<int F>void probe(string tag){
 auto a=files("select");vector<string>txt(a.size());
 ifstream f("path17/work/"+tag+".params",ios::binary|ios::ate);auto size=f.tellg();f.seekg(0);
 assert(f&&size>0&&int64_t(size)%7840==0);
 vector<Policy>w(size/7840);
 for(auto&v:w)v.load(f);
 assert(f&&f.peek()==EOF);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  Study d(a[j],"select");explore17::Arc<true,F>p;p.prepare(".");vector<Sim>s(w.size());int last=0;
  d.visit(p,[&](auto&u,const Event&e,const Side&,int frame,int q,int y){
   if(frame!=last){for(auto&v:s){if(last)v.sink.flush();v.reset();}last=frame;}
   if(u.writing){for(auto&v:s)v.sink.post(q,y,frame==1,true);return;}
   int16_t f[W];features(u,e,f);
   for(int k=0;k<int(s.size());k++)s[k].step(w[k],f,u.t,y,e.role==37,frame==1,u.predict+256*((u.residue+32)>>6),q,u.record);
  });
  ostringstream z;z<<setprecision(16);
  for(int k=0;k<int(s.size());k++){
   auto&v=s[k].sink;v.flush();auto&b=w[k];
   z<<d.m.id<<','<<k<<','<<v.cost<<','<<v.total<<','<<v.first<<','<<v.ep<<','<<v.digest<<','<<s[k].limit<<'\n';
  }
  txt[j]=z.str();if(j%6==0)cerr<<j<<endl;
 }
 string raw="i,arm,cost,payload,first,ep,hash,limit\n";for(auto&v:txt)raw+=v;
 save17("active_"+tag,raw);
}

int main(int argc,char**argv){
 setup();for(int i=1;i<argc;i++){
  string name=argv[i];if(name.substr(0,2)=="17")probe<17>(name);
  else if(name.substr(0,2)=="19")probe<19>(name);else abort();
 }
}
