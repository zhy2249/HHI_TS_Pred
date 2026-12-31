#include "addfit.h"
using namespace fold;
struct A {int r; double w;int sum=0;};
constexpr int S=4;
constexpr double step=tick/S;
constexpr int NMAX=72;
int outputRow(int s){return clamp((s+194)>>2,0,96);}
inline double nll(const A&o,int delta=0){
 int state=outputRow(o.sum+delta);
 return loss[o.r][state]+o.w*(loss[512+o.r][state]-loss[o.r][state]);
}
struct Moment{double g=0,h=0;};
double pi_[512][385];
constexpr double ridge=8.;
double reg(int w){return ridge*step*step*w*w;}
void refit(Learner& z, int d, string dest, int qp, int lim){
 int n=z.obs.size();
 vector<A> data(n);vector<int> length(n,d);vector<vector<U>> codes(d,vector<U>(n));
 int w[32][64]{};
 for(int j=0;j<d;j++)for(int k=0;k<64;k++)w[j][k]=S*z.track[j].T[k].d;
 for(int i=0;i<n;i++){
  auto &u=z.obs[i];if(z.raw[i].x[13] && z.raw[i].x[13]<=qp)length[i]=lim;auto &p=data[i]; p.r=u.r; p.w=u.wish;
  for(int j=0;j<length[i];j++){codes[j][i]=u.bin[j];p.sum+=w[j][u.bin[j]];}
 }
 auto obj=[&](){
   double s=0;for(const auto&q:data)s+=nll(q);
   for(int j=0;j<d;j++)for(int k=0;k<64;k++)s+=reg(w[j][k]);
   return s;
 };
 double base=0;for(auto u:data){u.sum=0;base+=nll(u);}
 double initial=obj();
 for(int it=0;it<5;it++){
  const double last=obj();
  for(int jj=0;jj<d;jj++){
   int j=it%2?jj:d-1-jj;
   Moment m[64]{};auto &code=codes[j];
   for(int i=0;i<n;i++){
    if(j>=length[i])continue;auto&a=data[i];double p=pi_[a.r][clamp(a.sum+192,0,384)];
    auto&v=m[code[i]];v.g+=a.w-p;v.h+=p*(1-p);
   }
   int updates[64][7]{}; double cost[64][7]{};
   for(int k=0;k<64;k++){
    const int old=w[j][k];double u=(m[k].g/step-2*ridge*old)/(m[k].h+2*ridge);
    int center=clamp(old+int(lround(u)),-NMAX,NMAX);
    for(int h=0;h<7;h++){
     int x=h==0?old:h==1?0:clamp(center+h-4,-NMAX,NMAX);
     if(it<2)x=center;
     updates[k][h]=x-old;cost[k][h]=reg(x);
    }
   }
   if(it>=2)for(int i=0;i<n;i++){
    if(j>=length[i])continue;int a=code[i];for(int h=0;h<7;h++)cost[a][h]+=nll(data[i],updates[a][h]);
   }
   int move[64];
   for(int k=0;k<64;k++){
    int idx=int(min_element(cost[k],cost[k]+7)-cost[k]);w[j][k]+=(move[k]=updates[k][idx]);
   }
   for(int i=0;i<n;i++)if(j<length[i])data[i].sum+=move[code[i]];
  }
  if(it>=2)verify(obj()<=last+1e-5,"monotone discrete optimization");
 }
 ofstream out(dest+"/"+to_string(z.g)+".add");
 out<<d<<" 6\n";
 for(int j=0;j<d;j++){
   for(auto t:z.track[j].cut)out<<t.f<<" "<<t.t<<" ";out<<"\n";
   for(int k=0;k<64;k++)out<<w[j][k]<<" ";out<<"\n";
 }
 ofstream stats(dest+"/"+to_string(z.g)+".value");
 stats<<setprecision(16)<<d<<" "<<n<<" "<<obj()<<" "<<base<<" "<<initial<<"\n";
}

int main(){
 init();
 for(int r=0;r<512;r++)for(int t=-192;t<=192;t++)pi_[r][t+192]=1/(1+((511.5-r)/(r+.5))*exp(-t*step));
 for(string name:{"joint","focus","flow","cut"}){
   string p="tier/"+name+"/",out="retrained/"+name;
   fs::create_directories(out);fs::copy_file(p+"short",out+"/short",fs::copy_options::overwrite_existing);
   int qp=0,sz[20];ifstream shortplan(p+"short");shortplan>>qp;for(int&v:sz)shortplan>>v;
   #pragma omp parallel for schedule(dynamic)
   for(int g=0;g<20;g++){
    Learner z;z.load(".",g);ifstream in(p+to_string(g)+".add");int d,f;in>>d>>f;verify(d>=0&&f==6,"dimensions");
    z.track.resize(d);
    for(int j=0;j<d;j++){
      auto &b=z.track[j];for(auto&t:b.cut)in>>t.f>>t.t;
      for(auto&t:b.T){int w;in>>w;t.d=int(lround(w*.25));}verify(!in.fail(),"weight");
      for(int i=0;i<(int)z.raw.size();i++){
       int addr=0;for(int k=0;k<W;k++)addr|=int(z.raw[i].x[b.cut[k].f]<=b.cut[k].t)<<k;
       z.obs[i].bin[j]=addr;
      }
    }
    refit(z,d,out,qp,sz[g]);
   }
   cout<<name<<" fitted"<<endl;
 }
}
