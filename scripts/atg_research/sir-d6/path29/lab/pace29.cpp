#include "pace29.hpp"
namespace pace {
struct Learner{
 Gain theta,m,v,actual;
 void init(){
  for(int j=0;j<M;j++){
   theta.decay.x[j]=-6;
   theta.learn.x[j]=logf(j<8?.001f:.0005f);
  }
 }
 void build(int config){
  for(int j=0;j<M;j++){
   bool available=!(config==1&&j>=8||config==2&&j<8);
   float a=1-expf(theta.decay.x[j]);float k=expf(theta.learn.x[j]);
   actual.decay.x[j]=a;actual.learn.x[j]=available?k:0;
  }
 }
 void adjust(int tick,const Delta&a,const Delta&b,float lr){
  if(!a.n&&!b.n)return;
  auto update=[&](float&x,float&mean,float&var,float g,float lo,float hi){
   assert(isfinite(g));g=clamp(g,-300.f,300.f);mean=.85f*mean+.15f*g;var=.98f*var+.02f*g*g;
   x=clamp(x+lr*mean/(sqrtf(var)+.0001f),lo,hi);
  };
  for(int j=0;j<M;j++){
   float ds=(a.g.decay.x[j]+b.g.decay.x[j])*(actual.decay.x[j]-1);
   float dc=(a.g.learn.x[j]+b.g.learn.x[j])*actual.learn.x[j];
   update(theta.decay.x[j],m.decay.x[j],v.decay.x[j],ds,-10.397f,-.10f);
   update(theta.learn.x[j],m.learn.x[j],v.learn.x[j],dc,-11.5f,-3.15f);
  }
 }
 void convert(Plan&z){
  for(int j=0;j<M;j++){
   z.memory[j]=clamp<long>(lrint(32768.*actual.decay.x[j]),0,32767);
   z.sensitivity[j]=clamp<long>(lrint(524288.*actual.learn.x[j]/M_LN2),0,32767);
  }
 }
};
void learn(const vector<Stream>&v,int config,int epochs){
 vector<int>list(v.size());iota(list.begin(),list.end(),0);mt19937 gen(8663);
 Learner tasks[37];for(auto&t:tasks){t.init();t.build(config);}
 int tick=0;double start=omp_get_wtime();Workspace wk[2];array<Delta,37> sums[2]{};
 auto save=[&](int epoch){
  string name="R"+to_string(config)+"e"+to_string(epoch);
  Plan table[37]{};Gain real[37]{};
  for(int k=0;k<37;k++){tasks[k].convert(table[k]);real[k]=tasks[k].actual;}
  p5::save5(dir+name+".act",table,sizeof table);p5::save5(dir+name+".real",real,sizeof real);
  cerr<<name<<' '<<omp_get_wtime()-start<<endl;
 };
 save(0);
 for(int i=0;i<epochs;i++){
  shuffle(list.begin(),list.end(),gen);
  constexpr int mini=4;
  #pragma omp parallel num_threads(2)
  {
   int id=omp_get_thread_num();assert(omp_get_num_threads()==2);
   for(int j=0;j<list.size();j+=mini){
    sums[id]={};
    #pragma omp for schedule(static,1)
    for(int l=0;l<37;l++)for(int h=j;h<min(int(list.size()),j+mini);h++){
     for(auto&x:v[list[h]].token[l])fit(x,tasks[l].actual,sums[id][l],wk[id],config!=3);
    }
    #pragma omp single
    {
     tick++;float phase=(i+float(j)/list.size())/epochs;float lr=.105f*(.55f+.45f*cos(M_PI*phase));
     for(int l=0;l<37;l++){tasks[l].adjust(tick,sums[0][l],sums[1][l],lr);tasks[l].build(config);}
    }
   }
  }
  save(i+1);
 }
}
}
int main(int argc,char**argv){
 using namespace pace;setup();load();auto ls=files("train");vector<pace::Stream> v(ls.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  v[i].populate(ls[i]);if(i%12==0)cerr<<"read "<<i<<' '<<omp_get_wtime()-start<<endl;
 }
 for(int j=1;j<argc;j++)learn(v,stoi(argv[j]),12);
}
