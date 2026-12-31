#include "flex30.hpp"
#include "wire30.hpp"
namespace tests30{
using namespace delta30;
struct Scalar{
 int h[8]{},D[37][8]{};uint64_t visits=0,writes=0;int peakZ=0,peakTemp=0;int hiDiff=0;
 template<int N,int bits,bool free>inline int run(const united30::Reader<N,bits,free>&model,const delta30::Token&q,const delta30::Key&key,int y){
  auto&v=model.fixed.items[q.slot];auto&p=model.readout[q.role];
  int16_t x[8];auto raw=q.obs();memcpy(x,&raw,16);
  int bot=0,top=0,score=0;
  auto a=model.book.template read<0>(key),b=model.book.template read<1>(key);assert(_mm_movemask_epi8(_mm_cmpeq_epi8(a,b))==65535);
  int16_t test[8];memcpy(test,&a,16);auto&z=D[q.role];
  for(int j=0;j<8;j++){
   int term=0;
   for(int k=0;k<N;k++){
    auto u=model.book.term[key.id(k)];
    if constexpr(bits==4)term+=64*(int((u>>(8*(j%4)+4*(j/4)))&15)-8);
    else term+=8*int(int8_t(u>>(8*j)));
   }
   assert(test[j]==term);
   int alpha=v.w[j]+((p.u[j]*((q.u>>1)-128)+64)>>7)+((p.v[j]*q.s+32)>>6);
   int obs=((z[j]+2)>>2)+64*int(v.correction[j]);
   score+=64*alpha*((h[j]+term+4)>>3)+obs*x[j];
   int decay=((h[j]+(free?0:term))*v.decay[0][j]+128)>>8;
   if(!free)decay-=term;
   int residual=(model.temporal[free?q.slot:q.role][j]*term+32)>>6;
   int impulse=(q.s*v.drive[0][j]+4)>>3;
   int before=decay+residual+impulse+16*v.bias[y][j];
   peakTemp=max(peakTemp,abs(before));peakZ=max(peakZ,abs(term));
   h[j]=std::clamp(before,-12288,12288);
  }
  int out=step28::row(q.u,64*q.s+((score+32)>>6));int err=1024*y-(2*out+1);
  for(int j=0;j<8;j++){
   int k=(model.rates[q.role].k[0][j]*x[j]+1024)>>11;
   int e=(k*err+512)>>10;
   assert(e==((k*(-(2*out+1))+512)>>10)+y*k);
   z[j]=clamp(z[j]+e,-32768,32767);hiDiff=max(hiDiff,abs(z[j]));
  }
  visits++;return out;
 }
};
template<int N,int bits,bool free>struct Tester{
 united30::Wrapper<N,bits,free> app;
 Scalar check;
 uint64_t digest=0;Measure w;
 void init(string name,unsigned long long code){app.weights.load(prefix+name+".bin",code);}
 void begin(bool first){
  if(!first)w.flush();
  app.reset();memset(check.h,0,sizeof check.h);memset(check.D,0,sizeof check.D);
 }
 void step(const Event&e,const Side&s,const delta30::Token&t){
  app.amount=t.s;app.secondary=t.c;
  auto ev=e;ev.y^=1;int r=app.query(ev,s);app.commit(e.y);
  if(e.role==37)assert(r==512);
  else{
   int gold=check.run(app.weights,t,t.key,e.y);
   assert(gold==r);
   int16_t h[8],d[8];memcpy(h,app.memory.h.h,16);memcpy(d,app.memory.live[e.role].d,16);
   for(int k=0;k<8;k++)assert(check.h[k]==h[k]&&check.D[e.role][k]==d[k]);
  }
  w.post(r,e.y,e.seq==0,e.role==37);
 }
 void end(int i,string name,ostream&o){
  w.flush();o<<i<<','<<name<<','<<w.digest<<','<<w.total<<','<<check.visits<<','<<check.peakZ<<','<<check.peakTemp<<','<<check.hiDiff<<','<<sizeof(app.weights)<<','<<sizeof(app.memory)<<','<<sizeof(app.temp)<<'\n';
 }
};
void run(const vector<string>&tags,const vector<uint64_t>&codes){
 setup();pull29::load();auto ls=files("select");vector<string>out(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,"select");int seq=-1;
  Tester<4,4,false>a;Tester<4,8,false>b;Tester<8,4,true>c;
  a.init(tags[0],codes[0]);b.init(tags[1],codes[1]);c.init(tags[2],codes[2]);
  for(int j=0;j<d.x.n;j++){
   auto&e=d.x[j];auto&s=d.s[j];
   if(seq!=e.seq){a.begin(seq<0);b.begin(seq<0);c.begin(seq<0);seq=e.seq;}
   delta30::Token t{};if(e.role!=37)t.bind(e,s,d.score[j],d.signedSum[j],0,e.y);
   a.step(e,s,t);b.step(e,s,t);c.step(e,s,t);
  }
  ostringstream o;a.end(m.id,tags[0],o);b.end(m.id,tags[1],o);c.end(m.id,tags[2],o);out[i]=o.str();
 }
 string t="i,label,digest,payload,n,peakF,peakTemp,peakD,bank,state,temporary\n";
 for(auto&s:out)t+=s;
 p5::save5("path30/tables/integer.csv",t.data(),t.size());
}
}
int main(int argc,char**argv){
 assert(argc==7);tests30::run({argv[1],argv[3],argv[5]},{stoull(argv[2]),stoull(argv[4]),stoull(argv[6])});
}
