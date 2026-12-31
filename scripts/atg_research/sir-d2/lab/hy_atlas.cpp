#include "project.hpp"
struct Bundle{
 bool linear=false;
 int g,j,m,n,bits;double value[64],h[64],center;
 int flip=0,scale=1,offset=0,order[6]{},key[64]{},inverse[64]{},codes[64]{};
};
struct Atlas{
 int K,D,r,values[256][4]{};vector<Bundle> record;
 void input(std::string file){
  ifstream f2("meta/"+file.substr(1)+".lin");ifstream f("models/"+file+".coeff");int g,j,m;
  while(f>>g>>j>>m){
   Bundle u{};u.g=g;u.j=j;u.m=m;
   u.bits=__builtin_popcount(m);u.n=1<<u.bits;f>>u.center;u.offset=lround(u.center);
   for(int j=0;j<u.n;j++)f>>u.value[j];
   for(int j=0;j<u.n;j++)f>>u.h[j];
   int g2,j2,tag;f2>>g2>>j2>>tag;assert(f2&&g==g2&&j==j2);
   if(tag){
    u.linear=true;u.scale=0;u.flip=-1;
    for(int i=0;i<u.bits;i++)u.order[i]=lround(u.value[1<<i]-u.value[0]);
    double delta=0,count=0;
    for(int a=0;a<u.n;a++){
     for(int i=0;i<u.bits;i++)if(a>>i&1)u.key[a]+=u.order[i];
     delta+=u.h[a]*(u.value[a]-u.key[a]);count+=u.h[a];
    }
    u.offset=lround(delta/count);
   }
   assert(f);record.push_back(u);
  }
  assert(record.size()==354);
 }
 void initbook(std::string file){
  ifstream f("meta/"+file+".book");f>>r>>K;D=1<<r;
  assert(K<=256&&D<=4);for(int j=0;j<K;j++)for(int k=0;k<D;k++)f>>values[j][k];assert(f);
 }
 // A permutation is chosen once per static channel. Only the coordinates internal to a response have to be searched.
 double pick(Bundle &u,bool broad){
  if(!u.m||u.linear)return 0;
  int n=u.n,b=u.bits;double opt=1.e100;
  int m1=min(r,b),kneed=1<<m1,active[64]{},ref[64]{},oldorder[6];
  copy(u.order,u.order+b,oldorder);int oldflip=u.flip;
  if(broad){
   double energy=0,sum=0;
   for(int k=0;k<n;k++){energy+=pow(u.value[k]-u.offset,2)*u.h[k];sum+=u.h[k];}
   u.scale=1<<clamp(int(lround(log2(max(sqrt(energy/sum)/4.,.01)))),0,5);
  }
  int min0=0,max0=broad?b:1;
  for(int i=min0;i<max0;i++)for(int j=0;j<(broad&&m1==2?b:1);j++){
   if(m1==2&&broad&&i==j)continue;
   int perm[6]={};
   if(broad){perm[0]=i;perm[1]=j;int t=m1;for(int c=0;c<b;c++)if(c!=i&&(m1<2||c!=j))perm[t++]=c;}
   else copy(oldorder,oldorder+b,perm);
   for(int x=0;x<n;x++){int y=0;for(int k=0;k<b;k++)y|=(x>>k&1)<<perm[k];active[x]=y;}
   for(int flip=0;flip<(broad?kneed:1);flip++){
    int sign=broad?flip:oldflip;
    for(int x=0;x<n;x++)ref[x]=active[x^sign];
    for(int sc=1;sc<=32;sc*=2){
     if(broad&&(sc*2<u.scale||sc>u.scale*2))continue;
     double loss=0;int chosen[64]{};
     for(int a=0;a<n;a+=kneed){
      double best=1.e100;int bestk=0;double h[4]{},v[4]{};
      for(int l=0;l<kneed;l++){int m=ref[a+l];h[l]=u.h[m];v[l]=u.value[m]-u.offset;}
      for(int k=0;k<K;k++){
       double err=0;
       for(int l=0;l<D;l++){double diff=v[l]-values[k][l]*sc;err+=h[l]*diff*diff;}
       if(err<best){bestk=k;best=err;}
      }
      chosen[a/kneed]=bestk;loss+=best;if(loss>=opt)break;
     }
     if(loss<opt){
      opt=loss;u.flip=sign;u.scale=sc;
      copy(perm,perm+b,u.order);copy(chosen,chosen+n/kneed,u.codes);
      for(int i0=0;i0<n;i0++){u.key[ref[i0]]=i0;u.inverse[i0]=ref[i0];}
     }
    }
   }
  }
  return opt;
 }
 void update(){
  double nom[256][4]{},den[256][4]{};
  for(auto&u:record)if(u.m&&!u.linear){
   double grad=0,weight=0;
   for(int j=0;j<u.n;j++){
    int k=u.codes[j/D],l=j%D,a=u.inverse[j];double h=u.h[a];
    grad+=h*(u.value[a]-u.scale*values[k][l]);weight+=h;
   }
   u.offset=lround(grad/weight);
   double norm=1./sqrt(max(1.,weight/15000));
   for(int j=0;j<u.n;j++){
    int k=u.codes[j/D],l=j%D,a=u.inverse[j];double h=u.h[a]*norm;
    nom[k][l]+=u.scale*h*(u.value[a]-u.offset);den[k][l]+=u.scale*u.scale*h;
   }
  }
  for(int j=1;j<K;j++)for(int k=0;k<D;k++)if(den[j][k]>0)values[j][k]=clamp(int(lround(nom[j][k]/den[j][k])),-15,15);
 }
 void solve(){
  for(int j=0;j<10;j++){
   double a=0;
   for(auto&u:record)a+=pick(u,j==0||j==6);
   if(j!=9)update();
  }
 }
 void write(string nm){
  ofstream out("models/"+nm+".indexed"),code("models/"+nm+".atlas");
  code<<r<<" "<<K<<"\n";
  for(int j=0;j<K;j++){for(int i=0;i<D;i++)code<<values[j][i]<<' ';code<<'\n';}
  for(auto&u:record){
   out<<u.g<<' '<<u.j<<' '<<u.m<<" 0";code<<u.g<<' '<<u.j<<' '<<u.m<<' '<<u.offset<<' '<<u.scale<<' '<<u.flip;
   for(int i=0;i<u.bits;i++)code<<' '<<u.order[i];
   if(u.m&&!u.linear)for(int j=0;j<(u.n+D-1)/D;j++)code<<' '<<u.codes[j];
   code<<'\n';
   for(int j=0;j<u.n;j++){
    int a=u.key[j];out<<' '<<u.offset+(u.linear?a:(u.m?u.scale*values[u.codes[a/D]][a%D]:0));
   }
   out<<'\n';
  }
 }
};
int main(int argc,char**argv){
 for(int i=1;i<argc;i++){
  string x=argv[i],nm="u"+x;Atlas a;
  a.input("t"+x.substr(0,x.find('_')));a.initbook(x);a.solve();a.write(nm);cerr<<nm<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
