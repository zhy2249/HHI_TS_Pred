#include "training.hpp"
int index0[64][64],fc[20][32][6];
std::ofstream flagout;
struct Cut{
 bool linear=false;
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

  double G[7][7]{},b0[7]{};
  for(int a=0;a<64;a++){
   double x[7]{1};
   for(int i=0;i<6;i++)x[i+1]=a>>i&1;
   for(int i=0;i<7;i++){
    b0[i]+=x[i]*sum[a];
    for(int j=0;j<7;j++)G[i][j]+=x[i]*x[j]*h[a];
   }
  }
  double top=-1e100;
  Cut best;
  for(int m=0;m<64;m++){
   if(lock&&m!=r.m)continue;
   int d=__builtin_popcount(m),k=1<<d;Cut c{};c.m=m;
   for(int i=0;i<64;i++){int x=index0[m][i];c.v[x]+=sum[i];c.h[x]+=h[i];}
   double v=0;
   for(int i=0;i<k;i++){v+=c.v[i]*c.v[i]/c.h[i];c.v[i]/=c.h[i];}
   if(d){
    double fee=12*hits0[g][j]/cap0[g]+k0*k/cap0[g];
    for(int i=0;i<6;i++)if(m>>i&1)fee+=price[i];
    v-=cost*fee;
   }
   if((!lock||!r.linear)&&v>top){top=v;best=c;}
   if(d&&(!lock||r.linear)){
    int ind[7]{},l=1;double a[7][8]{},beta[7]{};
    for(int i=0;i<6;i++)if(m>>i&1)ind[l++]=i+1;
    for(int i=0;i<l;i++){for(int k=0;k<l;k++)a[i][k]=G[ind[i]][ind[k]];a[i][l]=b0[ind[i]];}
    for(int i=0;i<l;i++){
     assert(a[i][i]>.001);
     for(int j=i+1;j<l;j++){
      double tmp=a[j][i]/a[i][i];
      for(int k=i;k<=l;k++)a[j][k]-=tmp*a[i][k];
     }
    }
    double val=0;
    for(int i=l-1;i>=0;i--){
     double u=a[i][l];for(int k=i+1;k<l;k++)u-=beta[k]*a[i][k];
     beta[i]=u/a[i][i];val+=beta[i]*b0[ind[i]];
    }
    double fee=.42*d*hits0[g][j]/cap0[g]+k0*(d+1)/cap0[g];
    for(int i=0;i<6;i++)if(m>>i&1)fee+=price[i];
    val-=cost*fee;
    if(val>top){
     for(int i=0;i<k;i++){c.v[i]=beta[0];for(int t=1;t<l;t++)if(i>>(t-1)&1)c.v[i]+=beta[t];}
     c.linear=true;best=c;top=val;
    }
   }
  }
  r=best;
  for(size_t i=0;i<n;i++){
   int a=s.k[i][j];if(a==255)continue;
   e[i]-=base.m[s.task[i]]*r.v[index0[r.m][a]];
  }
 }
 void learn(ostream&out,double mem,bool share){
  for(int i=0;i<6;i++)for(int j=0;j<w;j++)update(i%2?w-1-j:j,share,mem,i>=4);
  for(int j=0;j<w;j++){
   auto&r=terms[j];int n=1<<__builtin_popcount(r.m);
   double a=0,b=0;
   for(int i=0;i<n;i++){a+=r.v[i]*r.h[i];b+=r.h[i];}
   flagout<<g<<" "<<j<<" "<<r.linear<<"\n";out<<g<<' '<<j<<' '<<r.m<<' '<<a/b;
   for(int i=0;i<n;i++)out<<' '<<r.v[i];
   for(int i=0;i<n;i++)out<<' '<<r.h[i];out<<'\n';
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
  string key=argv[i];flagout.open("meta/"+key+".lin");ofstream out("models/t"+key+".coeff");out<<setprecision(12);
  double price=stoi(key.substr(1))*1e-6;
  for(int g=0;g<20;g++)if(g!=12){
   Train d;d.read(g,false,147000,0);
   Coordinate learner(d,price);learner.learn(out,key[0]=='A'?30:80,key[0]!='C');
  }
  flagout.close();cerr<<key<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
