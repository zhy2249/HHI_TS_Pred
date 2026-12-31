// Offline numerical maximisation of regularized likelihood ratios on a fixed alphabet.
// Features are quantized, outputs are integer log-odds corrections in units log(2)/32.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
struct Cell { double g=0,h=0; };
inline double value(double g,double h,double l){return g*g/(l+h);}
extern "C" void generate(int N,int F,int B,int M,int depth,double rate,double reg,const unsigned char*X,const unsigned char*Y,const unsigned short*R,int*rules,int*step) {
 vector<int> ids(N);vector<double> d(N),g(N),h(N);
 for(int i=0;i<N;i++)d[i]=log((R[i]+.5)/(511.5-R[i]));
 for(int t=0;t<M;t++){
  fill(ids.begin(),ids.end(),0);
  for(int i=0;i<N;i++){double p=1/(1+exp(-d[i]));g[i]=Y[i]-p;h[i]=p*(1-p);}
  for(int j=0;j<depth;j++){
   double high=-1;int best=0,cut=0;int nodes=1<<j;
   vector<Cell> c(nodes*B);
   for(int f=0;f<F;f++){
    fill(c.begin(),c.end(),Cell{});auto v=X+f*N;
    for(int i=0;i<N;i++){auto &a=c[ids[i]*B+v[i]];a.g+=g[i];a.h+=h[i];}
    double q[64]={};
    for(int k=0;k<nodes;k++){
     auto p=c.data()+B*k;double G=0,H=0;
     for(int n=0;n<B;n++){G+=p[n].g;H+=p[n].h;}
     double a=0,b=0;
     for(int n=0;n<B-1;n++){
      a+=p[n].g;b+=p[n].h;
      q[n]+=value(a,b,reg)+value(G-a,H-b,reg);
     }
    }
    for(int n=0;n<B-1;n++)if(q[n]>high){high=q[n];best=f;cut=n;}
   }
   rules[(t*depth+j)*2]=best;rules[(t*depth+j)*2+1]=cut;
   for(int i=0;i<N;i++)ids[i]=2*ids[i]+(X[best*N+i]>cut);
  }
  vector<Cell> totals(1<<depth);
  for(int i=0;i<N;i++){auto&c=totals[ids[i]];c.g+=g[i];c.h+=h[i];}
  auto out=step+(t<<depth);
  for(int j=0;j<(1<<depth);j++)out[j]=clamp(int(round((32./log(2.))*rate*totals[j].g/(reg+totals[j].h))),-31,31);
  for(int i=0;i<N;i++)d[i]+=out[ids[i]]*(log(2.)/32.);
 }
}
