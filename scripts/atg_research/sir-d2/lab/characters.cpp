#include "training.hpp"
int index0[64][64],fc[20][32][6];
int ordermax=6;
bool mixdirect=false;
struct Cut{
 int nd=-1,who[20]{}; double beta[20]{};
 int m=0;double score=0,v[64]{},h[64]{};
};
double cap0[20],hits0[20][32];
vector<pair<unsigned,double>> calls[20];
struct Coordinate{
 Train&s;
 int g,w;size_t n;
 vector<double>e;
 Cut terms[32]{};
 double lam;
 Coordinate(Train&ds,double price):s(ds),g(ds.g),w(width[g]),n(ds.w.size()),e(ds.y),lam(price){
  for(int j=0;j<w;j++){
   terms[j].m=63;
   for(int i=0;i<64;i++)terms[j].v[i]=rule[g][j].w[i];
  }
  for(size_t i=0;i<n;i++)e[i]-=s.teacher[i];
 }
 void update(int j,bool shared,double k0,bool lock){
  auto&r=terms[j];const auto&base=rule[g][j];double sum[64]{},h[64]{},old2=0;
  for(int i=0;i<64;i++){h[i]=.7;sum[i]=.7*base.w[i];}
  for(size_t i=0;i<n;i++){
   int a=s.k[i][j];if(a==255)continue;
   int m=base.m[s.task[i]];double t=e[i]+r.v[index0[r.m][a]]*m;
   sum[a]+=s.w[i]*m*t;h[a]+=s.w[i]*m*m;e[i]=t;
  }
  double price[6]{};
  for(const auto&[mask,freq]:calls[g])if(mask>>j&1){
   bool used[2048]{};
   if(shared)for(int t=0;t<w;t++)if(t!=j&&(mask>>t&1))
     for(int b=0;b<6;b++)if(terms[t].m>>b&1)used[fc[g][t][b]]=true;
   for(int b=0;b<6;b++)if(!used[fc[g][j][b]])price[b]+=freq;
  }
  double cost=lam*double(n)*2*log(2.)/(unit*unit);
  double top=-1e100;
  Cut best;
  for(int m=0;m<64;m++){
   if(lock&&m!=r.m)continue;
   int d=__builtin_popcount(m),k=1<<d;Cut c{};c.m=m;
   for(int i=0;i<64;i++){int x=index0[m][i];c.v[x]+=sum[i];c.h[x]+=h[i];}
   double v=0;
   for(int i=0;i<k;i++){v+=c.v[i]*c.v[i]/c.h[i];c.v[i]/=c.h[i];}
   if(d){
    double fee=6*hits0[g][j]/cap0[g]+k0*k/cap0[g];
    for(int i=0;i<6;i++)if(m>>i&1)fee+=price[i];
    v-=cost*fee;
   }
   if(v>top){top=v;best=c;}
  }

  // Discrete characters of six bits, weighted by observed curvature.
  auto fwht=[](double *p){
   for(int k=1;k<64;k*=2)for(int i=0;i<64;i+=2*k)for(int j=i;j<i+k;j++){
    double v=p[j],w=p[j+k];p[j]=v+w;p[j+k]=v-w;
   }
  };
  double W[64],B[64],G[64][64];copy(h,h+64,W);copy(sum,sum+64,B);
  fwht(W);fwht(B);
  for(int i=0;i<64;i++)for(int j=0;j<64;j++)G[i][j]=W[i^j];
  int seen[64]{},used=0,chosen[20]{};double diag[20]{},rhs[20]{},U[20][64]{},val=0;
  double acc=0;
  if(!mixdirect)top=-1e100;
  for(int step=0;step<=ordermax;step++){
   int pivot=-1;double mx=-1;
   for(int a=step?1:0;a<(step?64:1);a++)if(!seen[a]){
    double val0=B[a]*B[a]/G[a][a];if(val0>mx){mx=val0;pivot=a;}
   }
   int p=pivot;assert(p>=0&&G[p][p]>0);
   seen[p]=1;chosen[step]=p;
   rhs[step]=B[p]/G[p][p];diag[step]=G[p][p];
   for(int k=0;k<64;k++)U[step][k]=G[p][k]/diag[step];
   for(int k=0;k<64;k++)if(!seen[k]){
    double w=G[k][p];B[k]-=w*rhs[step];
    for(int l=0;l<64;l++)if(!seen[l])G[k][l]-=w*U[step][l];
   }
   val+=mx;used|=p;
   if(step)acc+=(.54+.24*(__builtin_popcount(p)-1))*hits0[g][j]/cap0[g]+k0*4/cap0[g];
   double fee=acc;
   for(int i=0;i<6;i++)if(used>>i&1)fee+=price[i];
   if(val-fee*cost>top+1.e-8){
    top=val-fee*cost;Cut tmp;
    tmp.m=used;tmp.nd=step;
    for(int k=step;k>=0;k--){
     double u=rhs[k];
     for(int l=k+1;l<=step;l++)u-=U[k][chosen[l]]*tmp.beta[l];
     tmp.who[k]=squeeze(chosen[k],used);tmp.beta[k]=u;
    }
    int count=1<<__builtin_popcount(used);
    for(int a=0;a<count;a++)for(int i=0;i<=step;i++)tmp.v[a]+=__builtin_parity(a&tmp.who[i])?-tmp.beta[i]:tmp.beta[i];
    for(int a=0;a<64;a++)tmp.h[squeeze(a,used)]+=h[a];
    best=tmp;
   }
  }
  r=best;
  for(size_t i=0;i<n;i++){
   int a=s.k[i][j];if(a==255)continue;
   e[i]-=base.m[s.task[i]]*r.v[index0[r.m][a]];
  }
 }
 void learn(ostream&out,double mem,bool share){
  for(int i=0;i<6;i++)for(int j=0;j<w;j++)update(i%2?w-1-j:j,share,mem,false);
  for(int j=0;j<w;j++){
   auto&r=terms[j];int n=1<<__builtin_popcount(r.m);
   double a=0,b=0;
   for(int i=0;i<n;i++){a+=r.v[i]*r.h[i];b+=r.h[i];}
   out<<g<<' '<<j<<' '<<r.m<<' '<<a/b;
   for(int i=0;i<n;i++)out<<' '<<r.v[i];
   for(int i=0;i<n;i++)out<<' '<<r.h[i];
   out<<' '<<r.nd;
   for(int i=0;i<=r.nd;i++)out<<' '<<r.who[i]<<' '<<r.beta[i];out<<'\n';
  }
 }
};
int main(int argc,char**argv){
 base0();ifstream fs("meta/pred.txt"),log("meta/traffic.txt");int g0,k;unsigned flag;double a,b,c;
 while(log>>g0>>k>>flag>>a>>b>>c){calls[g0].push_back({flag,a});cap0[g0]=b;}
 ifstream mass("meta/masses.txt");
 for(int i=0;i<64;i++)for(int j=0;j<64;j++)index0[i][j]=squeeze(j,i);
 for(int g=0;g<20;g++)for(int j=0;j<width[g];j++){
  for(int&u:fc[g][j])fs>>u;mass>>hits0[g][j];assert(mass&&fs);
 }
 for(int i=1;i<argc;i++){
  string key=argv[i];ofstream out("models/t"+key+".coeff");out<<setprecision(12);
  mixdirect=key[0]=='Y';
  ordermax=mixdirect?9:stoi(key.substr(1));
  double price=mixdirect?stoi(key.substr(1))*1e-6:0;
  for(int g=0;g<20;g++)if(g!=12){
   Train d;d.read(g,false,147000,0);
   Coordinate learner(d,price);learner.learn(out,key[0]=='A'?30:80,key[0]!='C');
  }
  cerr<<key<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
