#include "addfit.h"
using namespace fold;
struct A{int r; double wish; int sum=0;};
using Tab=array<int,64>;
double pi_[512][385];
constexpr double slope=tick/4;
constexpr double lambda=12.;
double penalty(int s){return lambda*slope*slope*s*s;}
int state(int t){return clamp((t+194)>>2,0,96);}
double price(const A&p,int inc){
 int s=state(p.sum+inc);
 return loss[p.r][s]+p.wish*(loss[512+p.r][s]-loss[p.r][s]);
}
void quantize(int g,const string&src,const string&where){
 const string fn=to_string(g);
 auto raw=readall<Record>("fit/"+fn+".u16");
 auto q=readall<float>("dictionary/"+fn+".f32");verify(q.size()==raw.size(),"training");
 ifstream file(src+"/"+fn+".add");int D,W;file>>D>>W;
 verify(D>=0&&W==6,"size");
 int qplim=0,fams[20]{};ifstream plan(src+"/short");plan>>qplim;for(int&x:fams)plan>>x;verify(!plan.fail(),"short");
 vector<A> obs(raw.size());vector<vector<uint8_t>> address(D,vector<uint8_t>(raw.size()));
 vector<Tab> weights(D);
 vector<array<Test,6>> tests(D);
 for(unsigned j=0;j<obs.size();j++)obs[j]={raw[j].x[1],.85*q[j]+.15*raw[j].y};
 for(int d=0;d<D;d++){
   for(auto&t:tests[d])file>>t.f>>t.t;
   for(int&v:weights[d])file>>v;
   verify(!file.fail(),"model");
   for(unsigned j=0;j<obs.size();j++){
     if(raw[j].x[13] && raw[j].x[13]<=qplim && d>=fams[g]){address[d][j]=64;continue;}
     int idx=0;int b=0;
     for(auto t:tests[d])idx+=int(raw[j].x[t.f]<=t.t)<<b++;
     address[d][j]=idx;obs[j].sum+=weights[d][idx];
   }
 }
 raw.clear();raw.shrink_to_fit();
 auto cost=[&](){
  double total=0.;for(auto&p:obs)total+=price(p,0);
  for(auto&t:weights)for(int y:t)total+=penalty(y);return total;
 };
 double start=cost();
 for(int iter=0;iter<5;iter++){
  for(int h=0;h<D;h++){
   int d=iter%2?D-1-h:h;
   auto&c=address[d];Tab&v=weights[d];
   double grad[64]{},curv[64]{},target[64]{};
   for(unsigned j=0;j<obs.size();j++){
    if(c[j]==64)continue;auto&u=obs[j];double p=pi_[u.r][clamp(u.sum+192,0,384)];
    curv[c[j]]+=p*(1-p);
    grad[c[j]]+=u.wish-p;
   }
   for(int i=0;i<64;i++){
    curv[i]+=2*lambda;
    target[i]=v[i]+(grad[i]/slope-2*lambda*v[i])/curv[i];
   }
   vector<Tab> choices;
   for(int jump:{1,2,4,8}){
     double best=1.e100;Tab pick;
     for(int center=2;center<=13;center++){
       Tab newtable;double total=0;
       for(int k=0;k<64;k++){
         int y=jump*clamp(int(round(target[k]/jump)),-center,15-center);
         double diff=y-target[k];total+=curv[k]*diff*diff;
         newtable[k]=y;
       }
       if(total<best){pick=newtable;best=total;}
     }
     choices.push_back(pick);
   }
   if(iter)choices.push_back(v);
   vector<double> costs(choices.size());
   for(unsigned j=0;j<obs.size();j++){
     if(c[j]==64)continue;int i=c[j];
     for(unsigned a=0;a<choices.size();a++)costs[a]+=price(obs[j],choices[a][i]-v[i]);
   }
   for(unsigned a=0;a<choices.size();a++)for(int i=0;i<64;i++)costs[a]+=penalty(choices[a][i]);
   Tab m=choices[min_element(costs.begin(),costs.end())-costs.begin()];
   for(unsigned j=0;j<obs.size();j++)if(c[j]<64)obs[j].sum+=m[c[j]]-v[c[j]];
   v=m;
  }
 }
 ofstream out(where+"/"+fn+".add");out<<D<<" 6\n";
 for(int i=0;i<D;i++){
   for(auto t:tests[i])out<<t.f<<" "<<t.t<<" ";out<<"\n";
   for(int v:weights[i])out<<v<<" ";out<<"\n";
 }
 ofstream stat(where+"/"+fn+".cost");stat<<setprecision(14)<<start<<" "<<cost()<<"\n";
}
int main(int argc,char**argv){
 init();
 for(int r=0;r<512;r++)for(int d=-192;d<=192;d++)pi_[r][d+192]=1/(1+((511.5-r)/(r+.5))*exp(-d*slope));
 for(int arg=1;arg<argc;arg++){
  string src=argv[arg],dest="nibble/"+src.substr(src.find_last_of('/')+1);fs::create_directories(dest);fs::copy_file(src+"/short",dest+"/short",fs::copy_options::overwrite_existing);
  #pragma omp parallel for schedule(dynamic)
  for(int g=0;g<20;g++)quantize(g,src,dest);
  cout<<dest<<" done"<<endl;
 }
}
