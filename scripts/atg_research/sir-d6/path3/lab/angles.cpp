#include "addresses.hpp"
struct Counter{
 double g=0,v=0,ref=0;
 void add(double y,double p,double s=0.){g+=y-p;v+=p*(1.-p);ref+=s;}
};
struct Mean{double val=0;int n=0;};
constexpr int D=12;
const char* tags[D]={"vote","spread","l1","activity","disagreement","positive","negative","polarized","project","rare","support","excess"};
constexpr int C=128;
Mean mean6[38][232];
int pi[232][64]{};
int count0[232]{};
Counter scalar[2][38][D][C],atom[2][38][232][64];
struct Indicators{
 int num[D];
 void get(const Cell6&a,const Tick&e){
  double plus=0,minus=0,mx=0,mn=0;int pos=0,neg=0,n=0,rare=0,low=0;
  for(int j=0;j<a.n;j++){
   auto&s=mean6[e.role][a.slots[j]];double v=a.value[j]-s.val;
   mx=max(mx,v);mn=min(mn,v);plus+=max(0.,v);minus+=max(0.,-v);
   pos+=v>2;neg+=v<-2;n++;
   int freq=pi[a.slots[j]][a.key[j]];rare+=freq*128<count0[a.slots[j]];low+=freq*32<count0[a.slots[j]];
  }
  double mass=plus+minus;int f=(e.host>=256);int d=e.host-e.base;
  num[0]=clamp(pos-neg+15,0,31)*4+2*(d<0)+f;
  num[1]=min(31,int(mx-mn)/4)*4+2*(d<0)+f;
  num[2]=min(31,int(mass)/8)*4+2*(d<0)+f;
  num[3]=min(15,min(pos,neg))*8+e.base/64;
  num[4]=min(15,int(min(plus,minus))/8)*8+e.base/64;
  num[5]=min(31,int(plus)/6)*4+2*(d<0)+f;
  num[6]=min(31,int(minus)/6)*4+2*(d<0)+f;
  num[7]=clamp(int(15*(plus-minus)/(mass+1))+15,0,31)*4+2*(d<0)+f;
  num[8]=clamp(int(mx+mn)/5+8,0,15)*8+e.base/64;
  num[9]=min(15,rare)*8+e.base/64;
  num[10]=min(15,low)*8+e.base/64;
  num[11]=min(15,height(abs(a.score)))*8+e.base/64;
 }
};
struct Price {double score[2][D+4]{},var[2][D+4]{},cross[2][D+4]{};long n=0,total=0;};
const double gain=16/log(2.);
int main(){
 setup();dic.get();ofstream out("path3/tables/angle.csv");out<<setprecision(15)<<"i,target,role,n,total,method,saved,alignment,quad\n";
 for(int pass=0;pass<3;pass++){
  ifstream f(pass<2?"work/train.txt":"work/select.txt");Meta m;int count=0;
  while(m.next(f)){
   Timeline v(m);Captured y(m);size_t ptr=0;Price zz[38]{};
   for(int i=0;i<int(v.n);i++){
    auto&e=v[i];int g=whichGroup(e.c);if(!width6[g])continue;
    Cell6 a{};a.collect(g,y.a+ptr,e);ptr+=width6[g];assert(ptr<=y.n);
    int r=e.role;auto&result=zz[r];result.n++;result.total+=a.n;
    if(!pass){
     for(int j=0;j<a.n;j++){
      auto&mean=mean6[r][a.slots[j]];mean.n++;mean.val+=a.value[j];
      pi[a.slots[j]][a.key[j]]++;count0[a.slots[j]]++;
     }
     continue;
    }
    Indicators indicator;indicator.get(a,e);
    for(int u=0;u<2;u++){
     int q=u?e.flux:e.host;double p=prob(q);int b=e.y;
     auto report=[&](int j,double h){
      double delta=clamp(h,-1.,1.);int row=quantrow(q,delta);
      result.score[u][j]+=price[q][b]-price[row][b];result.var[u][j]+=delta*delta*p*(1-p);
      result.cross[u][j]+=delta*(b-p);
     };
     for(int j=0;j<D;j++){
      auto&z=scalar[u][r][j][indicator.num[j]];
      if(pass==1)z.add(b,p);else report(j,z.g/(z.v+24));
     }
     double sum=0,mx=0,vr=0;
     for(int j=0;j<a.n;j++){
      auto&z=atom[u][r][a.slots[j]][a.key[j]];
      if(pass==1)z.add(b,p);
      else{
       double d=z.g/(z.v+32);
       sum+=d;vr+=d*d;
       if(abs(d)>abs(mx))mx=d;
      }
     }
     if(pass==2){
      report(D,sum/max(1,a.n));report(D+1,sum/sqrt(max(1,a.n)));
      report(D+2,.5*mx);report(D+3,.5*sum/max(1.,sqrt(vr)));
     }
    }
   }
   assert(ptr==y.n);
   if(pass==2)for(int u=0;u<2;u++)for(int r=0;r<38;r++){
    auto&z=zz[r];if(!z.n)continue;
    for(int j=0;j<D+4;j++)out<<m.id<<','<<u<<','<<r<<','<<z.n<<','<<z.total<<','<<(j<D?tags[j]:j==D?"average":j==D+1?"root":j==D+2?"max":"half")<<','<<z.score[u][j]<<','<<z.cross[u][j]<<','<<z.var[u][j]<<'\n';
   }
   if(++count%20==0)cerr<<pass<<" "<<count<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
  }
  if(!pass)for(auto&r:mean6)for(auto&x:r)if(x.n)x.val/=x.n;
 }
}
