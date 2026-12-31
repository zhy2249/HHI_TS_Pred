#include "flex30.hpp"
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
template<int kind,int news,int mask>void fit(const Data&data,int epochs,int step){
 string label="G"+to_string(kind)+"r"+to_string(news)+"m"+to_string(mask);
 auto net=make_unique<Learn>();
 ifstream f(prefix+label+"e6.f32",ios::binary);f.read((char*)&net->m,sizeof(Matrix));assert(f&&f.peek()==EOF);
 label+="e6q"+to_string(step);
 net->pack(step);vector<int>order(data.tiles.size());iota(order.begin(),order.end(),0);mt19937 rng(30712);int tick=0;
 double t0=omp_get_wtime();
 for(int i=0;i<epochs;i++){
  shuffle(order.begin(),order.end(),rng);
  constexpr int mini=32;
  #pragma omp parallel num_threads(2)
  {
   int id=omp_get_thread_num();assert(omp_get_num_threads()==2);
   for(int j=0;j<order.size();j+=mini){
    for(int q=j+id;q<min(int(order.size()),j+mini);q+=2)work<kind,news,mask>(data.tiles[order[q]],net->q,net->g[id],net->temp[id],.20f);
    #pragma omp barrier
    #pragma omp single
    {
     float progress=(i+float(j)/order.size())/epochs;
     float lr=.00125f*(.525f+.475f*cosf(M_PI*progress));
     net->update(++tick,lr,kind);net->pack(step);
    }
   }
  }
  string anchor=prefix+label+"e"+to_string(1+i)+".f32";
  p5::save5(anchor,&net->q,sizeof net->q);
  cerr<<label<<" "<<i+1<<' '<<omp_get_wtime()-t0<<endl;
 }
}
}
int main(int argc,char**argv){
 using namespace delta30;
 setup();pull29::load();delta30::Data data;data.init();
 for(int i=1;i<argc;i++){
  string name=argv[i];
  if(name=="G2r3m255q4"){fit<2,3,255>(data,4,4);continue;}
  if(name=="G2r3m255q8"){fit<2,3,255>(data,4,8);continue;}
  if(name=="G2r3m255q64"){fit<2,3,255>(data,4,64);continue;}
  if(name=="G2r3m15q8"){fit<2,3,15>(data,4,8);continue;}
  if(name=="G2r3m15q64"){fit<2,3,15>(data,4,64);continue;}
  if(name=="G0r3m255q8"){fit<0,3,255>(data,4,8);continue;}
  if(name=="G1r3m255q8"){fit<1,3,255>(data,4,8);continue;}
  if(name=="G3r3m255q8"){fit<3,3,255>(data,4,8);continue;}
  abort();
 }
}
