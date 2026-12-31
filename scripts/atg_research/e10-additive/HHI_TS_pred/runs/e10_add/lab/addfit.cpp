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
constexpr double ridge=12.;
double reg(int w){return ridge*step*step*w*w;}
void refit(Learner& z, int d, string dest){
 int n=z.obs.size();
 vector<A> data(n);vector<vector<U>> codes(d,vector<U>(n));
 int w[32][64]{};
 for(int j=0;j<d;j++)for(int k=0;k<64;k++)w[j][k]=S*z.track[j].T[k].d;
 for(int i=0;i<n;i++){
  auto &u=z.obs[i];auto &p=data[i]; p.r=u.r; p.w=u.wish;
  for(int j=0;j<d;j++){codes[j][i]=u.bin[j];p.sum+=w[j][u.bin[j]];}
 }
 auto obj=[&](){
   double s=0;for(const auto&q:data)s+=nll(q);
   for(int j=0;j<d;j++)for(int k=0;k<64;k++)s+=reg(w[j][k]);
   return s;
 };
 double base=0;for(auto u:data){u.sum=0;base+=nll(u);}
 double initial=obj();
 for(int it=0;it<4;it++){
  const double last=obj();
  for(int jj=0;jj<d;jj++){
   int j=it%2?jj:d-1-jj;
   Moment m[64]{};auto &code=codes[j];
   for(int i=0;i<n;i++){
    auto&a=data[i];double p=pi_[a.r][clamp(a.sum+192,0,384)];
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
    int a=code[i];for(int h=0;h<7;h++)cost[a][h]+=nll(data[i],updates[a][h]);
   }
   int move[64];
   for(int k=0;k<64;k++){
    int idx=int(min_element(cost[k],cost[k]+7)-cost[k]);w[j][k]+=(move[k]=updates[k][idx]);
   }
   for(int i=0;i<n;i++)data[i].sum+=move[code[i]];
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
int main(int argc,char**argv){
 init();verify(argc==3,"root model");
 for(int r=0;r<512;r++)for(int d=-192;d<=192;d++)pi_[r][d+192]=1/(1+((511.5-r)/(r+.5))*exp(-d*step));
 string root=argv[1],name=argv[2],dir=root+"/"+name;
 vector<int> depths{2,4,6,8,10,12,15,18,22,26,30};
 for(int d:depths)fs::create_directories(dir+"/"+to_string(d));
 const int order[20]={0,1,4,5,7,9,10,12,13,16,2,3,6,14,15,17,18,19,8,11};
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
   int g=order[i];Learner z;z.load(root,g);
   if(name!="history")z.axes.erase(remove_if(z.axes.begin(),z.axes.end(),[&](auto &a){
     int f=a.f;return (f>=112&&f<=127);
   }),z.axes.end());
   z.generate(30);
   for(int d:depths)refit(z,d,dir+"/"+to_string(d));
   #pragma omp critical
   cout<<name<<" "<<g<<" "<<z.obs.size()<<endl;
 }
}
