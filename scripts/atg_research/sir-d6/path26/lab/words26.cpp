#include "field25.hpp"
namespace words26{
using namespace span25;
struct Trace {
 uint16_t index[12];
 int16_t z[16];
};
static_assert(sizeof(Trace)==56);
void run(string part,unsigned stride){
 auto ls=files(part);
 vector<vector<Trace>> frame(ls.size());vector<string>summary(ls.size());double t=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,part);Full x;x.init(d);
  size_t all=0,closes=0,flags=0,active=0,num=0;long long wraps[4]{},drift[4]{};
  auto sig=d.visit(x,[&](Full&u,const Event&e,const Side&s,int f,int q,int y){
   unsigned j=all++;if(u.writing)return;
   ++active;bool stop=!(u.hist.level&&y&&u.hist.part<7);closes+=stop;
   if(ticket(j,m.id)%stride)return;
   Trace&r=frame[i].emplace_back();
   auto node=u.word.kind?_mm256_setzero_si256():u.z;memcpy(r.z,&node,32);
   __m256i val[12],base=node;
   for(int k=0;k<12;k++){
    int n=u.word.in(k);assert(n>=0&&n<1536);r.index[k]=n;val[k]=u.net.expand(n);base=_mm256_add_epi16(base,val[k]);
   }
   assert(!memcmp(&base,&u.feed,32));
   for(int sh=3;sh<=6;sh++){
    auto sum=_mm256_setzero_si256();
    for(int k=0;k<12;k++)sum=_mm256_add_epi16(sum,_mm256_srai_epi16(_mm256_add_epi16(val[k],_mm256_set1_epi16(1<<(sh-1))),sh));
    int16_t l[16];memcpy(l,&sum,32);
    for(int b:l){wraps[sh-3]+=b<-128||b>127;drift[sh-3]+=abs(b);}
   }
   ++num;
  });
  ostringstream msg;msg<<m.id<<','<<sig<<','<<active<<','<<closes<<','<<num;
  for(int j=0;j<4;j++)msg<<','<<wraps[j]<<','<<drift[j];
  msg<<'\n';summary[i]=msg.str();if(i%9==0)cerr<<m.id<<" "<<omp_get_wtime()-t<<endl;
 }
 string rows="i,digest,active,close,n,wrap3,m3,wrap4,m4,wrap5,m5,wrap6,m6\n";
 string file="path26/work/"+part+".words";ofstream f(file,ios::binary);
 for(int i=0;i<ls.size();i++){rows+=summary[i];f.write((char*)frame[i].data(),frame[i].size()*sizeof(Trace));}
 f.close();assert(f);p5::save5("path26/tables/"+part+"_words.csv",rows.data(),rows.size());
}
void dump(){
 Teacher x;x.load18("path24/work/Joint24.bin",".");
 alignas(32) int16_t z[1536][16];uint16_t ids[1536];
 for(int i=0;i<1536;i++){auto y=x.net.expand(i);memcpy(z[i],&y,32);ids[i]=x.net.addr(i)&511;}
 p5::save5("path26/work/origin.i16",z,sizeof(z));p5::save5("path26/work/wordindex.u16",ids,sizeof(ids));
}
}
int main(){setup();words26::dump();words26::run("select",48);words26::run("train",96);}
