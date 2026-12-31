#include "look21.hpp"
#include "income21.hpp"
namespace share21{
struct Frame{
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
   int j=p.token&511;
   int g=(p.net.palette[j]>>(4*bit))&15;
   auto v=Instance<false>::get4(p.net.event[2*j+bit]);
   _mm_storeu_si128((__m128i*)shrink,_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)p.net.lut[g][1]),v));
  }
 }
};
struct Moments{
 double n=0,g[W21]{},H[W21][W21]{};
 void record(double err,double weight,const double*x,int cols){
  n++;
  for(int i=0;i<cols;i++){
   if(x[i]==0.)continue;
   g[i]+=x[i]*err;double h=x[i]*weight;
   #pragma omp simd
   for(int j=0;j<=i;j++)H[i][j]+=h*x[j];
  }
 }
 void join(const Moments&m){
  n+=m.n;
  for(int i=0;i<W21;i++){
   g[i]+=m.g[i];
   for(int j=0;j<=i;j++)H[i][j]+=m.H[i][j];
  }
 }
};
struct Count{
 Moments r[49],b[49][2];
 void reverse(const vector<Frame>&rows,const observation21::Wave&p,const run16::Tape&tx,const Input&source){
  double psi[16]{},O[16][16]{};
  // local derivative through the short history of the immediately following events
  for(int i=int(rows.size());i-->0;){
   const Frame&u=rows[i];int t=u.t,cols=8;
   alignas(64) double x[W21]{};
   x[0]=1;x[1]=u.z/32.;x[2]=fix3::scaleof(u.u)/16.;x[3]=u.k/8.;x[4]=u.drive/64.;x[5]=(int(u.r)-u.u)/64.;x[6]=u.corr/8.;x[7]=2*prob4(u.u)-1.;
   if(t<37){
    int g=st2::family[source[u.at].c];
    list21 v{};v.build(tx,g,t,u.at);assert(v.sum==u.z);
    cols=8+prior16::width[g];
    for(int j=0;j<prior16::width[g];j++)x[8+j]=v.terms[j]*(1./16);
   }
   double q0=prob4(u.q),err=u.y-q0,w=q0*(1-q0);
   r[t].record(err,w,x,cols);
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
    b[t][u.y].record(future,max(0.,mass),x,cols);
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
 static_assert(sizeof(Count)==147*(1+W21+W21*W21)*sizeof(double));
 for(int t=0;t<49;t++){
  agg[0].r[t].join(agg[1].r[t]);
  for(int y=0;y<2;y++)agg[0].b[t][y].join(agg[1].b[t][y]);
 }
 string txt="i,digest,active,writes\n";for(auto&v:stats)txt+=v;
 p5::save5("path21/work/"+part+".mom",agg.get(),sizeof(Count));save21("mom_"+part,txt);
}
