#include "scope34.hpp"
namespace field34{
using namespace cache34;
constexpr int T=12;
constexpr int key[T]={59,61,65,27,29,50,56,51,54,55,48,62};
constexpr int off[T+1]={0,16,32,64,96,128,144,160,176,192,208,224,240};
using Base=united30::Reader<4,4,false>;
constexpr int total=13;
struct Endpoint{
 __m128i v[37],change;Measure measure;int kind,used;
 int8_t table[240][8]{};
 void enter(const Addr*a){
  change=_mm_setzero_si128();
  if(!a)return;
  for(int j=0;j<used;j++){
   auto b=table[off[j]+a->q[key[j]]];
   change=_mm_add_epi16(change,_mm_cvtepi8_epi16(_mm_loadl_epi64((const __m128i*)b)));
  }
 }
 void begin(bool first){memset(v,0,sizeof v);if(!first)measure.flush();enter(nullptr);}
 void step(const Base&m,int t,int y,int raw,bool first,__m128i x,__m128i v0,__m128i common,__m128i factor,__m128i xx[3],int s){
  auto&u=v[t];auto a=Base::Model::blend(v0,u);
  auto result=_mm_add_epi32(common,_mm_madd_epi16(x,a));
  int extra=step28::dot(_mm_madd_epi16(change,xx[kind]));
  int score=64*s+((step28::dot(result)+32)>>6)+extra;
  int q=step28::row(raw,score);
  auto rate=_mm_mulhrs_epi16(factor,_mm_set1_epi16(32*(y*1024-2*q-1)));
  u=_mm_adds_epi16(u,rate);measure.post(q,y,first,false);
 }
};
void sweep(){
 auto part=string("select");auto meta=files(part);vector<string>out(meta.size());
 Base m;m.load("path30/work/Slim30.bin",4232266631994003532ULL);double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<meta.size();j++){
  auto&item=meta[j];Source d(item,part);int frame=-1,k=0;
  Endpoint e[total]{};auto&b=e[0];
  ifstream f("path34/work/code.i8",ios::binary);
  for(int i=1;i<total;i++){
   e[i].kind=(i-1)/4;e[i].used=(i-1)%4<2?5:12;
   f.read((char*)e[i].table,sizeof e[i].table);
  }
  assert(f&&f.peek()==EOF);
  Base::Model state;
  for(int l=0;l<d.x.n;l++){
   auto&a=d.x[l];auto&s=d.s[l];int role=a.role,raw=a.u,y=a.y;
   if(a.seq!=frame){for(auto&r:e)r.begin(frame<0);frame=a.seq;state.reset();}
   if(k<d.nodes.size()&&d.nodes[k].at==l){
    auto&u=d.nodes[k++];Addr addr{};if(u.w)addr.bind(u);
    for(auto&r:e)r.enter(u.w?&addr:nullptr);
   }
   if(role==37){for(auto&r:e)r.measure.post(512,y,!frame,true);continue;}
   delta30::Key obs{};
   if(which(a)>=0){
    auto*t=s.val;obs.coefficient(t[2],t[3],t[6],t[7],t[8],t[12],t[14],t[15]);
   }else obs.coding(a.extra.sp,a.extra.occupied,a.extra.fr,a.extra.legal);
   auto z=_mm_srai_epi16(_mm_add_epi16(_mm_add_epi16(state.h.h[0],m.book.read<0>(obs)),_mm_set1_epi16(4)),3);
   int S=d.score[l],C=d.signedSum[l];
   auto&v=m.fixed.get(a.c);auto&g=m.readout[role];
   auto get=[](const int8_t*x){return step28::Chain<8,true>::read8(x);};
   auto w=_mm_add_epi16(get(v.w),_mm_add_epi16(_mm_mulhrs_epi16(get(g.u),_mm_set1_epi16(256*((raw>>1)-128))),_mm_mulhrs_epi16(_mm_slli_epi16(get(g.v),2),_mm_set1_epi16(S*128))));
   auto x=_mm_setr_epi16(64,S,C,(raw>>1)-128,int(a.extra.quality)-32,(int(a.lw)+a.lh-8)*8,(int(a.lw)-a.lh)*8,(int(a.depth)-3)*16);
   auto common=_mm_madd_epi16(z,_mm_slli_epi16(w,6));
   auto factor=_mm_mulhrs_epi16(_mm_slli_epi16(x,4),_mm_load_si128((const __m128i*)m.rates[role].k[0]));
   __m128i xx[]={w,z,x};
   for(auto&r:e)r.step(m,role,y,raw,!frame,x,get(v.correction),common,factor,xx,S);
   Base::Model::Temporary temp;
   int q=state.predict(temp,role,m,a.c,obs,raw,S,C,a.extra.quality,a.lw,a.lh,a.depth);
   state.commit(temp,role,v,y,S);assert(!memcmp(&state.live[role],&b.v[role],16));
  }
  assert(k==d.nodes.size());
  ostringstream s;s<<setprecision(15);
  for(int i=0;i<total;i++){auto&r=e[i].measure;r.flush();s<<item.id<<','<<i<<','<<r.digest<<','<<r.total<<','<<r.cost<<','<<r.first<<'\n';}
  out[j]=s.str();
  if(j%7==0)cerr<<j<<' '<<omp_get_wtime()-t0<<endl;
 }
 string txt="i,arm,digest,payload,nominal,first\n";for(auto&v:out)txt+=v;
 p5::save5("path34/tables/int.csv",txt.data(),txt.size());
}
}
int main(){setup();pull29::load();field34::sweep();}
