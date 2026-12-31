#include "common.hpp"
struct Stat{
 double g=0,h=0;
 double val(double lambda)const{return g*g/(h+lambda);}
};
double fit(Term&v,Sample&d,double lam,bool change=true,double eta=1.){
 Stat a[64];
 for(size_t i=0;i<d.size();i++){
  auto&z=a[v.addr[i]];z.g+=d.grad[i];z.h+=d.hes[i];
 }
 double gain=0;
 for(int i=0;i<v.size();i++){
  double g=a[i].g+(change?0:v.w[i]*a[i].h),h=a[i].h;
  v.w[i]=clamp(eta*g/(h+lam),-2.,2.);v.info[i]=h;gain+=a[i].val(lam);
 }
 return gain;
}
int split(Term&v,Sample&d,double lam){
 int size=v.size(),best=-1;double opt=-1;
 Stat a[64];
 for(size_t i=0;i<d.size();i++){
  auto&z=a[v.addr[i]];z.g+=d.grad[i];z.h+=d.hes[i];
 }
 for(int j:d.used){
  if(find(v.p,v.p+v.depth,j)!=v.p+v.depth)continue;
  Stat b[64];const auto&x=d.x[j];
  for(size_t i=0;i<d.size();i++){
   auto&z=b[v.addr[i]];z.g+=d.grad[i]*x[i];z.h+=d.hes[i]*x[i];
  }
  double gain=0;
  for(int i=0;i<size;i++){
   Stat c{a[i].g-b[i].g,a[i].h-b[i].h};
   gain+=b[i].val(lam)+c.val(lam);
  }
  if(gain>opt){opt=gain;best=j;}
 }
 return best;
}
void train0(Group&g,Sample&d,int round,int dep,double lam){
 g.g=d.g;
 for(int i=0;i<round;i++){
  d.refresh();Term v;v.addr.assign(d.size(),0);
  for(int j=0;j<dep;j++){
   int q=split(v,d,lam*(1<<(dep-1-j))*.5);
   if(q==-1)break;
   v.p[v.depth++]=q;
   for(size_t k=0;k<d.size();k++)v.addr[k]|=d.x[q][k]<<j;
  }
  assert(v.depth);fit(v,d,lam,true,.8);v.shift(d);g.terms.push_back(move(v));
 }
}
void refit(Group&g,Sample&d,int passes,double lam){
 for(auto&v:g.terms){v.map(d);v.shift(d);}
 for(int n=0;n<passes;n++){
  for(int k=0;k<int(g.terms.size());k++){
   auto&v=g.terms[(n%2)?g.terms.size()-1-k:k];
   d.refresh();v.shift(d,-1);fit(v,d,lam,false);v.shift(d);
  }
 }
 for(auto&v:g.terms){
  double den=0,avg=0;
  for(int i=0;i<v.size();i++){double h=v.info[i]+lam*.05;avg+=v.w[i]*h;den+=h;}
  float off=avg/den;g.bias+=off;
  for(int i=0;i<v.size();i++)v.w[i]-=off;
 }
}
int main(int argc,char**argv){
 assert(argc==12);init();
 string name=argv[1],from=argv[2];int budget=atoi(argv[3]),dep=atoi(argv[4]);float mix=atof(argv[5]);
 int cap=atoi(argv[6]),passes=atoi(argv[7]);int all=atoi(argv[8]);int f0=atoi(argv[9]),f1=atoi(argv[10]);int seed=atoi(argv[11]);
 Model model={};if(from!="-")model=loadM(from);
 for(int g=f0;g<f1;g++)if(g!=12){
  if(from=="-"){
   Sample d;d.read(g,min(48000,cap),mix,false,seed);
   train0(model[g],d,plan[budget][g],dep,1+3*mix);
   cout<<g<<" labels "<<d.used.size()<<" events "<<d.size()<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
  }
  if(passes){
   Sample d;d.read(g,cap,mix,all,seed+10);
   model[g].terms.resize(plan[budget][g]);model[g].bias=0;
   for(auto&v:model[g].terms){assert(v.depth);fill(v.w,v.w+64,0.f);}
   refit(model[g],d,passes,1+5*mix);
  }
  for(auto&v:model[g].terms)v.addr.clear();
 }
 save(name,model);
}
