#include "bundle32.hpp"
namespace kernel32{
struct Slot{
 unsigned start,width,mask,mode;
 int16_t k[4];
};
struct Params32{
 Slot slot[37];
};
struct Frame32{
 __m128i d[37];int16_t cell[37*64]{};
 void reset(){memset(this,0,sizeof(*this));}
 inline int post(const Slot&o,const Event32&z){
  int g=z.role;
  auto x=_mm_loadu_si128((const __m128i*)z.obs);
  auto a=_mm_mulhrs_epi16(d[g],_mm_set1_epi16(8192));
  int l=step28::dot(_mm_madd_epi16(x,a)),p=0;int16_t *active[4]{};
  auto*cur=cell+o.start;
  for(int j=0;j<4;j++)if(o.mask&(1<<j)){
   int v=z.bucket[j];
   if(o.mode==1)v=z.bucket[4+j]&63;
   if(o.mode==2)v=(v&3)*4+(v>>2);
   int index=v*int(o.width)>>(o.mode==1?6:4);
   active[j]=cur+index;p+=*active[j];cur+=o.width;
  }
  int q=step28::row(z.raw,z.low+((l+p*16+32)>>6));
  auto k=_mm_loadu_si128((const __m128i*)root.rates[g].k[0]);
  auto b=_mm_mulhrs_epi16(_mm_slli_epi16(x,4),k);
  int err=1024*z.y-2*q-1;
  d[g]=_mm_adds_epi16(d[g],_mm_mulhrs_epi16(b,_mm_set1_epi16(32*err)));
  for(int j=0;j<4;j++)if(active[j]){
   int delta=(int(o.k[j])*err+512)>>10;
   *active[j]=clamp(*active[j]+delta,-32768,32767);
  }
  return q;
 }
};
struct Path32{
 Frame32 state;Measure length;
 int first=0,seen=0;
 double rate[37]{};
 void start(){
  if(seen){length.flush();if(seen==1)first=length.total;}
  seen++;state.reset();
 }
};
void run(const string&label,const string&part){
 kernel32::init();auto ls=files(part);
 ifstream f(dir+label+".txt");int t;vector<Params32> p;
 while(f>>t){
  assert(t==p.size());auto&a=p.emplace_back();int occupied=0;
  for(int j=0;j<37;j++){
   auto&o=a.slot[j];o.start=occupied;
   f>>o.width>>o.mask>>o.mode;assert(o.width<=16&&o.mask<16);
   for(auto&x:o.k){f>>x;assert(x>=0&&x<1024);}
   occupied+=o.width*__builtin_popcount(o.mask);
  }
  assert(f&&occupied<=37*64);
 }
 assert(!p.empty());
 double start=omp_get_wtime();vector<string>txt(ls.size()),detail(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];vector<Path32>h(p.size());int cnt[37]{};
  visit(m,part,[&](const Event&e,const Event32*z,bool head){
   if(head)for(auto&v:h)v.start();
   if(!z){for(auto&v:h)v.length.post(512,e.y,e.seq==0,true);return;}
   cnt[e.role]++;
   for(int j=0;j<p.size();j++){
    auto&a=h[j];int q=a.state.post(p[j].slot[e.role],*z);
    a.length.post(q,e.y,e.seq==0,false);a.rate[e.role]+=price[q][e.y];
   }
  });
  ostringstream o,l;o<<setprecision(15);l<<setprecision(15);
  for(int j=0;j<p.size();j++){
   auto&v=h[j];v.start();auto&w=v.length;
   o<<m.id<<','<<j<<','<<w.digest<<','<<w.total<<','<<w.cost<<','<<v.first<<'\n';
   for(int g=0;g<37;g++)l<<m.id<<','<<j<<','<<g<<','<<cnt[g]<<','<<v.rate[g]<<'\n';
  }
  txt[i]=o.str();detail[i]=l.str();if(i%10==0)cerr<<part<<" "<<m.id<<' '<<omp_get_wtime()-start<<endl;
 }
 string out="i,label,digest,payload,nominal,first\n",roles="i,label,g,events,nominal\n";
 for(auto&s:txt)out+=s;for(auto&s:detail)roles+=s;
 string key="path32/tables/"+label+"_"+part;
 p5::save5(key+".csv",out.data(),out.size());p5::save5(key+"_roles.csv",roles.data(),roles.size());
}
}
int main(int argc,char**argv){
 assert(argc>2);for(int i=2;i<argc;i++)kernel32::run(argv[1],argv[i]);
}
