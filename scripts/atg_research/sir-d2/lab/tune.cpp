#include "project.hpp"
using vv=vector<double>;
struct Train{
 vector<array<U,32>>k;
 vector<int>task;
 vv w,y,pred,teacher;
 int g;
 void read(int group,bool all,int cap,double hard){
  g=group;File f("work/b"+to_string(g)+".data");int len=4+width[g],num=0;auto v=parts('b',g);
  for(auto&c:v)if(c.train||all)num+=c.n;
  mt19937 rng(75831+g);double total[2]{};vector<int>cfg;
  for(auto &c:v){
   auto*x=f.next(len*c.n);
   if(!c.train&&!all)continue;
   double nv=0.;for(int i=0;i<c.n;i++)nv+=c.weight[word(x+len*i)>>10];
   for(int i=0;i<c.n;i++){
    if(num>cap&&uint64_t(rng())*num>=(uint64_t(cap)<<32))continue;
    Cost q(x+i*len);array<U,32>b{};memcpy(&b[0],q.a,width[g]);k.push_back(b);
    double prob=(row(q.raw,q.old)+.5)/512;
    double var=prob*(1-prob);
    double sample=c.weight[q.t]*clamp(sqrt(120000./nv),.35,2.7);
    total[c.ra]+=sample;cfg.push_back(c.ra);
    double target=q.old+hard*clamp((q.truth-prob)/(var*unit),-360.,360.);
    y.push_back(target);w.push_back(sample*var);task.push_back(q.t);teacher.push_back(q.old);
   }
  }
  assert(f.end());for(size_t i=0;i<w.size();i++)w[i]*=w.size()/(2*total[cfg[i]]);
 }
 void learn(Model0&d,int passes,double prior0,ofstream&out){
  size_t n=w.size();auto *x=d.a[g];auto *b=rule[g];
  vv resid=y;
  for(int j=0;j<width[g];j++){
   auto&r=x[j];double h[64]{},score[64]{};
   for(size_t i=0;i<n;i++){
    int u=k[i][j];if(u==255)continue;
    int m=b[j].m[task[i]],a=r.idx[u];double hh=w[i]*m*m;
    h[a]+=hh;score[a]+=hh*b[j].w[u];
   }
   for(int u=0;u<64;u++){
    int a=r.idx[u];h[a]+=prior0;score[a]+=prior0*b[j].w[u];
   }
   double total=0,ss=0;
   for(int u=0;u<r.size();u++){r.val[u]=score[u]/h[u];total+=h[u];ss+=score[u];r.info[u]=h[u];}
   r.center=ss/total;
   for(size_t i=0;i<n;i++){
    int u=k[i][j];if(u==255)continue;
    resid[i]-=b[j].bias+b[j].m[task[i]]*r.val[r.idx[u]];
   }
  }
  for(int round=0;round<passes;round++)for(int l=0;l<width[g];l++){
    int j=round%2?width[g]-1-l:l;auto&r=x[j];double step[64]{};
    for(size_t i=0;i<n;i++){
     int u=k[i][j];if(u==255)continue;
     step[r.idx[u]]+=w[i]*b[j].m[task[i]]*resid[i];
    }
    for(int u=0;u<64;u++)step[r.idx[u]]+=prior0*(b[j].w[u]-r.val[r.idx[u]]);
    for(int a=0;a<r.size();a++){step[a]=clamp(step[a]/r.info[a],-40.,40.);r.val[a]+=step[a];}
    for(size_t i=0;i<n;i++){
     int u=k[i][j];if(u==255)continue;
     resid[i]-=b[j].m[task[i]]*step[r.idx[u]];
    }
  }
  for(int j=0;j<width[g];j++){
   auto&r=x[j];double ss=0,total=0;
   for(int i=0;i<r.size();i++){ss+=r.val[i]*r.info[i];total+=r.info[i];}
   out<<g<<" "<<j<<" "<<r.mask<<" "<<ss/total;for(int i=0;i<r.size();i++)out<<" "<<r.val[i];
   for(int i=0;i<r.size();i++)out<<" "<<r.info[i];out<<"\n";
  }
 }
};
int main(int argc,char**argv){
 assert(argc>=6);base0();map<string,unique_ptr<Model0>>x;map<string,ofstream>out;
 for(int i=5;i<argc;i++){
  string tag=argv[i];ifstream src("meta/"+tag+".sel");auto &ptr=x[tag];ptr=make_unique<Model0>();
  for(int g=0;g<20;g++)for(int j=0;j<width[g];j++){
   int m;src>>m;assert(src);ptr->a[g][j].index(m);
  }
  out[tag].open("models/"+string(argv[1])+tag+".coeff");out[tag]<<setprecision(12);
 }
 for(int g=0;g<20;g++)if(g!=12){
  Train a;a.read(g,atoi(argv[2]),atoi(argv[3]),atof(argv[4]));
  for(auto&[tag,m]:x)a.learn(*m,tag=="I"?0:4,1.,out[tag]);
  cerr<<g<<" "<<a.w.size()<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
