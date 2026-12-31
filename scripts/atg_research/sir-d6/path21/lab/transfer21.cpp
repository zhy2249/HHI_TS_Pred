#include "look21.hpp"
#include "income21.hpp"
#include "tune21.hpp"
namespace share21{
using namespace update21;
struct Frame{
 int16_t feed[16],target[16];
 int16_t d[16];uint8_t shrink[16];
 int16_t r,u,q,z,drive,corr,k;
 uint8_t t,group,y,live;
 uint32_t at;
 void fill(const observation21::Wave&p,const Event&e,int row,int bit,int index,int amount){
  t=p.t;y=bit;group=p.word.group;q=row;at=index;r=p.word.r;u=e.role==37?512:e.u;
  z=e.role==37?0:amount;k=p.stage;drive=p.value9(bit);corr=p.correction;
  _mm256_storeu_si256((__m256i*)d,p.orientation);
  live=p.word.kind==1&&bit&&p.hist.part<7;
  if(!live){
   alignas(32)int16_t b[16];_mm256_store_si256((__m256i*)b,p.feed);
   int k0=keyRow(4,p.word,bit);
   for(int l=0;l<16;l++){
    int coef=nibble(p.net.code[k0],l)-5;
    int m=(int(nibble(p.net.drift[2*group+bit],l))-8)*13;
    feed[l]=clamp(int(b[l]),-6000,6000);
    target[l]=int16_t(((drive*m+4)>>3)-((feed[l]*coef+2)>>2));
   }
   int j=p.token&511;
   int g=(p.net.palette[j]>>(4*bit))&15;
   auto v=Instance<false>::get4(p.net.event[2*j+bit]);
   _mm_storeu_si128((__m128i*)shrink,_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)p.net.lut[g][1]),v));
  }
 }
};
struct Count{
 R21 block[48];Split21 ids;uint64_t counter=0;
 void reverse(const vector<Frame>&rows,const observation21::Wave&p,const run16::Tape&tx,const Input&source){
  double psi[16]{},O[16][16]{};
  // local derivative through the short history of the immediately following events
  for(int i=int(rows.size());i-->0;){
   const Frame&u=rows[i];int t=u.t,cols=8;
   double q0=prob4(u.q),err=u.y-q0,w=q0*(1-q0);

   alignas(64)double d[16]{},a[16]{},c[16]{},oc[16]{};
   if(abs(u.k)<48)for(int l=0;l<16;l++)d[l]=u.d[l]*(M_LN2/262144.);
   double future=0.,mass=0.;
   if(!u.live){
    const auto*m=p.net.drift[2*u.group+u.y];
    for(int l=0;l<16;l++){
     a[l]=u.shrink[l]*(1./256);int coefficient=13*(int(nibble(m,l))-8);
     c[l]=8.*(1.-a[l])*coefficient;future+=c[l]*psi[l];
    }
    for(int l=0;l<16;l++){
     double f=0;
     #pragma omp simd reduction(+:f)
     for(int h=0;h<16;h++)f+=O[l][h]*c[h];
     oc[l]=f;mass+=f*c[l];
    }
    assert(mass>-1.e-7&&isfinite(mass));
    Query21 q;int extra=ids.read(tx,source[u.at],u.at);
    q.set(u.u,u.r,u.q,u.z,u.k,u.drive,extra,u.y);
    bool pick=(uint32_t(++counter)*2654435761u>>27)==0;
    block[u.group].add(q,u.feed,u.target,a,psi,O,pick);
    if(abs(u.drive)>=128){mass=future=0.;fill_n(oc,16,0.);}
   }else fill_n(a,16,1.);
   double h0=w+mass;
   for(int l=0;l<16;l++){psi[l]=a[l]*psi[l]+d[l]*(err+future);oc[l]*=a[l];}
   for(int l=0;l<16;l++){
    double l0=a[l],d0=d[l],k0=h0*d0+oc[l];
    #pragma omp simd
    for(int h=0;h<16;h++)O[l][h]=l0*O[l][h]*a[h]+k0*d[h]+d0*oc[h];
   }
  }
 }
};
}
using namespace share21;
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 setup();auto all=files(part);auto agg=make_unique<Count[]>(2);
 vector<string>stats(all.size());
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int th=0;th<2;th++){
  agg[th].ids.init();
  for(int i=th;i<int(all.size());i+=2){
   auto&m=all[i];Study d(m,part);run16::Tape tx;tx.load(".",m,d.x,"path16/work/keys/"+pad(m.id));
   observation21::Wave p;p.prepare(".");vector<Frame>seq;int frames=0,at=0,n=0,updates=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int f,int q,int y){
    if(frames!=f){agg[th].reverse(seq,p,tx,d.x);seq.clear();frames=f;}
    if(!p.writing){seq.emplace_back().fill(u,e,q,y,at,d.score[at]);n++;updates+=!seq.back().live;}
    at++;
   });
   agg[th].reverse(seq,p,tx,d.x);assert(size_t(at)==d.x.n&&frames==m.frames);
   stats[i]=to_string(m.id)+","+to_string(h)+","+to_string(n)+","+to_string(updates)+"\n";
   if(!(i%10))cerr<<i<<endl;
  }
 }
 for(int j=0;j<48;j++)agg[0].block[j].combine(agg[1].block[j]);
 string txt="i,digest,active,writes\n";for(auto&v:stats)txt+=v;
 p5::save5("path21/work/"+part+".gram",agg[0].block,sizeof(agg[0].block));save21("transfer_"+part,txt);
}
