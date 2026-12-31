#include "train34.hpp"
namespace delta30 {
struct Learn{
 Matrix m,g[2],avg,power,q;
 void pack(int step){
  auto*x=(float*)&q;auto*y=(float*)&m;
  for(int j=0;j<sizeof(Matrix)/4;j++){
   bool row=j>=24*37;int rem=j-24*37;
   int slot=!row?(j%24<16?0:6):rem>=K*56?7:(rem%56)/8;
   int low=slot==1?0:slot==7&&step<=8?-8:-128;int high=slot==1?255:slot==7&&step<=8?7:127;
   double scale=slot==1?256.:slot==2||slot==3?32.:slot==4||slot==6?64.:slot==7?double(step):64./M_LN2;
   x[j]=float(clamp<long>(lrint(y[j]*scale),low,high)/scale);
  }
 }
 Tape temp[2][L+1];
 Learn(){m.init();}
 void update(int tick,float lr,int kind){
  auto w=(float*)&m,s=(float*)&avg,a=(float*)&power,b=(float*)&g[0],c=(float*)&g[1];
  float eta=lr*sqrtf(1-powf(.99f,tick))/(1-powf(.88f,tick));
  for(int j=0;j<sizeof(Matrix)/4;j++){
   int z=j-24*37;int slot=z<0?(j%24<16?0:6):z>=K*56?7:(z%56)/8;
   if(slot==6&&((z<0&&kind!=2)||(z>=0&&kind!=0)))continue;
   float gain=slot==0?.33f:slot==1?.50f:slot==4?.42f:slot==5?.36f:slot==6?.55f:slot==7?1.f:1.f;
   float cap=slot==1?.99609375f:(slot==0||slot==5)?1.35f:slot==4?1.85f:slot==6?1.5f:slot==7?1.9375f:3.96875f;
   float bot=slot==1?0.f:-cap;
   float u=clamp(b[j]+c[j],-80.f,80.f);b[j]=c[j]=0;
   s[j]=.88f*s[j]+.12f*u;a[j]=.99f*a[j]+.01f*u*u;
   w[j]=clamp(w[j]+eta*gain*s[j]/(sqrtf(a[j])+.0001f),bot,cap);
  }
 }
};

struct Original{uint8_t a,b,c;};
using Backup=vector<vector<Original>>;
void prepare(Data&d,Backup&q){
 q.resize(d.samples.size());
 for(int i=0;i<d.samples.size();i++){
  q[i].reserve(d.samples[i].size());
  for(auto&v:d.samples[i])q[i].push_back({v.key.v[2],v.key.v[3],v.key.v[4]});
 }
}
void start(Data&data,const Backup&b,Learn&net,int mode){
 ifstream f("path30/work/G2r3m15e6.f32",ios::binary);f.read((char*)&net.m,sizeof(Matrix));assert(f&&f.peek()==EOF);
 int hist[2][64][64]{};
 for(int k=0;k<data.samples.size();k++){
  auto&seq=data.samples[k];
  for(int i=0;i<seq.size();i++){
   auto&key=seq[i].key;auto u=b[k][i];key.v[2]=u.a;key.v[3]=u.b;key.v[4]=u.c;orbit34::map(key,mode);
   if(key.v[0]<64)continue;
   hist[0][key.v[2]-64][u.a-64]++;hist[1][key.v[3]-64][u.b-64]++;
  }
 }
 if(mode==0||mode==8)return;
 auto old=net.m;
 for(int j=0;j<2;j++){
  int a=320+128*j;
  if((!j&&mode==5)||(j&&mode!=2&&mode!=3&&mode!=5))continue;
  for(int i=0;i<64;i++){
   int n=0;double sum[8]={};
   for(int k=0;k<64;k++)if(hist[j][i][k]){
    int cnt=hist[j][i][k];n+=cnt;
    for(int m=0;m<8;m++)sum[m]+=double(cnt)*old.z[a+k].x[m];
   }
   for(int m=0;m<8;m++)net.m.z[a+i].x[m]=sum[m]/max(n,1);
  }
 }
}
template<int mask>void fit(Data&data,const Backup&b,int mode){
 auto net=make_unique<Learn>();start(data,b,*net,mode);
 string label="R"+to_string(mode);
 double t0=omp_get_wtime();
 for(int j0=0;j0<2;j0++){
  memset(net->g,0,sizeof net->g);net->avg={};net->power={};
  int epochs=4;
  vector<int>order(data.tiles.size());iota(order.begin(),order.end(),0);mt19937 rng(30712);int tick=0;
  for(int i=0;i<epochs;i++){
   shuffle(order.begin(),order.end(),rng);
   constexpr int mini=32;
   #pragma omp parallel num_threads(2)
   {
    int id=omp_get_thread_num();assert(omp_get_num_threads()==2);
    for(int j=0;j<order.size();j+=mini){
     for(int k=j+id;k<min(int(order.size()),j+mini);k+=2)work<2,3,mask>(data.tiles[order[k]],j0?net->q:net->m,net->g[id],net->temp[id],.20f);
     #pragma omp barrier
     #pragma omp single
     {
      float progress=(i+float(j)/order.size())/epochs;
      float lr=(j0?.00125f:.0032f)*(.525f+.475f*cosf(M_PI*progress));
      net->update(++tick,lr,2);if(j0)net->pack(8);
     }
    }
   }
  }
  net->pack(8);
  p5::save5(prefix+label+"p"+to_string(j0)+".f32",&net->q,sizeof net->q);
  cerr<<label<<" "<<j0<<" "<<omp_get_wtime()-t0<<endl;
 }
}
}
int main(int argc,char**argv){
 using namespace delta30;
 setup();pull29::load();delta30::Data data;data.init();Backup b;prepare(data,b);
 for(int j=1;j<argc;j++){int v=stoi(argv[j]);assert(v>=0&&v<=8);if(v==8)fit<31>(data,b,v);else fit<15>(data,b,v);}
}
