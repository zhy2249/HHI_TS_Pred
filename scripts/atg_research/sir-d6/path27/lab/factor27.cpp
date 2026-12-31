#include "ref27.hpp"
namespace dwell27{
inline __m256i gate(const Reference&z,int y){
 auto row=z.net.event[(z.token&511)*2+y];
 int id=(z.net.palette[z.token&511]>>(4*y))&15;
 return _mm256_cvtepu8_epi16(_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)z.net.lut[id][1]),Instance<false>::get4(row)));
}
inline int pi(int p){return p==512?512:2*p+1;}
struct Trial:Reference{
 int method=0;
 int q=0;
 long long affected=0,sat=0;
 int query(const Event&e,const Side&s){return q=Full::query(e,s);}
 void commit(int y){
  bool has=permitted(y),both=permitted(1);
  if(!method||!has){Full::commit(y);return;}
  auto prev=state;
  if(method<=3){
   Full::commit(y);
   if(method==1||(method==2&&!both)||(method==3&&both)){state=prev;affected++;}
   return;
  }
  if(!both){Full::commit(y);return;}
  int p=pi(q);
  auto alt=apply(1-y);Full::commit(y);
  affected++;
  if(method<16){
   int keep=0;
   switch(method){
    case 4:break;
    case 5:p=pi(role==37?512:raw);break;
    case 6:p=512;break;
    case 7:keep=512;break;
    case 8:keep=1536;break;
    case 9:keep=1280;break;
    case 10:keep=768;break;
    case 11:keep=1152;break;
    case 12:keep=896;break;
    case 13:keep=1024;break;
    default:abort();
   }
   for(int j=0;j<16;j++){
    int cur=state.h[j],other=alt.h[j];
    int coeff=(((1024-keep)*(y?1024-p:p))+512)>>10;
    int v=cur+(((other-cur)*coeff+512)>>10);
    sat+=abs(v)>16128;state.h[j]=clamp(v,-16128,16128);
   }
  }else{
   alignas(32)int16_t g[16],a[16],f[16];
   _mm256_store_si256((__m256i*)g,gate(*this,y));
   _mm256_store_si256((__m256i*)a,gate(*this,1-y));
   _mm256_store_si256((__m256i*)f,feed);
   if(method<19)p=512;
   int factor=(method-16)%3;
   for(int j=0;j<16;j++){
    int k=(((a[j]-g[j])*(y?1024-p:p)+512)>>10);
    int offset=factor==0?0:factor==1?int(f[j]):int(f[j])/2;
    int v=state.h[j]+((k*(prev.h[j]+offset)+128)>>8);
    sat+=abs(v)>16128;state.h[j]=clamp(v,-16128,16128);
   }
  }
 }
};
void run(){
 auto items=files("select");vector<string>out(items.size());
 double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<int(items.size());i++){
  auto&m=items[i];Source d(m,"select");ostringstream lines;lines<<setprecision(17);
  for(int method:{0,1,2,3,4,5,6,7,8,9,10,11,12,13,16,17,18,19,20,21}){
   Trial z;z.init(d);z.method=method;
   int f=0;Measure w;double parts[7]{};
   auto sig=d.visit(z,[&](Trial&q,const Event&e,const Side&s,int frame,int r,int y){
    if(f!=frame){if(f)w.flush();f=frame;}
    w.post(r,y,f==1,e.role==37);parts[coarse(q.t)]+=price[r][y];
   });
   w.flush();assert(w.digest==sig&&z.j==d.x.n);
   lines<<m.id<<','<<method<<','<<sig<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<z.affected<<','<<z.sat;
   for(auto u:parts)lines<<','<<u;
   lines<<'\n';
  }
  out[i]=lines.str();if(i%4==0)cerr<<m.id<<" "<<omp_get_wtime()-t0<<endl;
 }
 string s="i,mode,digest,payload,cost,first,acted,saturation,g0,g1,g2,g3,g4,g5,g6\n";
 for(auto&x:out)s+=x;save27("factor",s);
}
}
int main(){setup();dwell27::run();}
