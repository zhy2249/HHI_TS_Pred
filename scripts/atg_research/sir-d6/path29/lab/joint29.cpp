#include "joint29.hpp"
namespace pull29 {
struct Trainer {
 All weights,grad[2],m,v;
 Mark workspace[2][L+1];
 Trainer(){
  weights.init();Model m;Value z;weights.pack(m,z);
  assert(!memcmp(&m,&lite,sizeof m)&&!memcmp(&z,&base,sizeof z));
 }
 void step(int tick,float lr,int test){
  auto a=(float*)&weights,b=(float*)&m,c=(float*)&v,x=(float*)&grad[0],y=(float*)&grad[1];
  float eta=lr*sqrtf(1-powf(.99f,tick))/(1-powf(.88f,tick));
  for(int j=0;j<sizeof(All)/sizeof(float);j++){
   float u=x[j]+y[j];x[j]=y[j]=0;
   float mul,lo,hi;
   if(j>=160*48){
    if(test==0)continue;
    int k=(j-160*48)>>6;auto&d=desc[k];
    if(((j&63)&~d.mask)!=0)continue;
    lo=d.lo;hi=d.hi;mul=18.f;
   }else{
    if(test==1)continue;
    int i=(j%48)/8;
    mul=i==0?.33f:i==1?.50f:i==4?.42f:i==5?.36f:1.f;
    hi=i==1?.99609375f:i==4?1.85f:(i==2||i==3)?3.96875f:1.35f;lo=i==1?0.f:-hi;
   }
   u=clamp(u,-80.f,80.f);b[j]=.88f*b[j]+.12f*u;c[j]=.99f*c[j]+.01f*u*u;
   a[j]=clamp(a[j]+eta*mul*b[j]/(sqrtf(c[j])+.0001f),lo,hi);
  }
 }
 void snapshot(string label){
  Model model;Value z;weights.pack(model,z);
  p5::save5(dir+label+".model",&model,sizeof model);p5::save5(dir+label+".values",&z,sizeof z);
  p5::save5(dir+label+".f32",&weights,sizeof weights);
 }
};
void run(const Data&data,int test,int epochs){
 auto w=make_unique<Trainer>();vector<int>list(data.work.size());iota(list.begin(),list.end(),0);
 mt19937 rng(74631);int count=0;double start=omp_get_wtime();constexpr int mini=48;
 for(int i=0;i<epochs;i++){
  shuffle(list.begin(),list.end(),rng);
  #pragma omp parallel num_threads(2)
  {
   assert(omp_get_num_threads()==2);int thread=omp_get_thread_num();
   for(int j=0;j<list.size();j+=mini){
    for(int k=j+thread;k<min<int>(list.size(),j+mini);k+=2)apply(w->weights,w->grad[thread],data.work[list[k]],w->workspace[thread],.20f,test!=2);
    #pragma omp barrier
    #pragma omp single
    {
     float f=(float(i)+float(j)/list.size())/epochs;
     float lr=.00125f*(.06f+.94f*(.5f+.5f*cosf(M_PI*f)));
     w->step(++count,lr,test);
    }
   }
  }
  string tag="P"+to_string(test)+"e"+to_string(1+i);w->snapshot(tag);
  cerr<<tag<<" "<<omp_get_wtime()-start<<endl;
 }
}
}
int main(int argc,char**argv){
 using namespace pull29;
 setup();load();{Trainer warm;}Data data;data.init();
 for(int i=1;i<argc;i++)run(data,stoi(argv[i]),4);
}
