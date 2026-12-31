#include "bundle32.hpp"
namespace kernel32{
struct Optimizer{
 Gain theta,m,v,law;
 void init(const Tune&o){
  for(int i=0;i<M;i++){
   float rate=i<8?(i<o.axes?.001f:0.f):(i<8+o.cells?.003f:0.f);
   theta.k[i]=rate?logf(rate):-100.f;law.k[i]=rate;
  }
 }
 void update(const Gradient&sum,float lr){
  if(!sum.n)return;
  for(int j=0;j<M;j++)if(law.k[j]){
   float u=std::clamp(law.k[j]*sum.sum.k[j],-300.f,300.f);assert(isfinite(u));
   float&a=m.k[j],&b=v.k[j];a=.85f*a+.15f*u;b=.98f*b+.02f*u*u;
   auto&z=theta.k[j];
   z=std::clamp(z+lr*a/(sqrtf(b)+.0001f),-11.5f,-3.15f);
   law.k[j]=expf(z);
  }
 }
};
void fit(const vector<Series>&bank,const Tune&opt,string tag,int epochs){
 double start=omp_get_wtime();mt19937 gen(8663);vector<int>list(bank.size());iota(list.begin(),list.end(),0);
 Optimizer group[37]{};for(auto&g:group)g.init(opt);
 vector<float>workspace[2];
 for(int i=0;i<epochs;i++){
  shuffle(list.begin(),list.end(),gen);
  #pragma omp parallel for schedule(dynamic,1)num_threads(2)
  for(int task=0;task<37;task++){
   auto&g=group[task];
   constexpr int mini=4;
   for(int j=0;j<list.size();j+=mini){
    Gradient grad;
    for(int k=j;k<min(int(list.size()),j+mini);k++)for(auto&s:bank[list[k]].frames[task])
     grad.accumulate(s,opt,g.law,workspace[omp_get_thread_num()]);
    float phase=(i+float(j)/list.size())/epochs;
    g.update(grad,.105f*(.55f+.45f*cosf(M_PI*phase)));
   }
  }
  if(i==epochs-1||i==(epochs/2)-1){
   string f=dir+tag+"_"+to_string(i+1);
   int16_t p[37][M]{};float q[37][M]{};
   for(int j=0;j<37;j++)for(int r=0;r<M;r++){
    q[j][r]=group[j].law.k[r];
    p[j][r]=clamp<long>(lrint(q[j][r]*524288./M_LN2),0,32767);
   }
   p5::save5(f+".i16",p,sizeof p);p5::save5(f+".f32",q,sizeof q);
   cerr<<tag<<' '<<i+1<<" elapsed "<<omp_get_wtime()-start<<endl;
  }
 }
}
}
int main(int argc,char**argv){
 using namespace kernel32;
 kernel32::init();auto ls=files("train");vector<Series>a(ls.size());double t0=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic,1)num_threads(2)
 for(int i=0;i<ls.size();i++){a[i].load(ls[i]);if(i%10==0)cerr<<"load "<<i<<" "<<omp_get_wtime()-t0<<endl;}
 ifstream f(dir+"plan.txt");string name;Tune opt;int epochs;
 while(f>>name>>opt.axes>>opt.cells>>opt.src>>opt.reduce>>opt.cut>>epochs)fit(a,opt,name,epochs);
}
