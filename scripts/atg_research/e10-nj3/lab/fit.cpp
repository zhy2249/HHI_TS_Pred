#include "dataset.inc"
 size_t n()const{return y.size();}
 void diff(){
  for(size_t i=0;i<n();i++){
   float p=1.f/(1.f+expf(-(prior[i]+score[i])));
   grad[i]=(y[i]-p)*wt[i];hess[i]=wt[i]*p*(1.f-p);
  }
 }
 void shift(const Unit&u,double factor){
  auto&k=key[u.id];req(k.size()==n(),"unknown field");
  float d[4][256]={};
  for(int i=0;i<4;i++)for(int j=0;j<64;j++)d[i][j]=float(u.m[i]*u.weight[j]*factor);
  for(size_t i=0;i<n();i++)if(!late||!short0[i])score[i]+=d[t[i]][k[i]];
 }
 using Hit=array<Stats,4>;
 Hit stats(int id){
  Hit a{};auto&k=key[id];
  for(size_t i=0;i<n();i++){
   unsigned c=k[i];if(c==255||(late&&short0[i]))continue;
   auto&z=a[t[i]];z.g[c]+=grad[i];z.h[c]+=hess[i];
  }
  return a;
 }
 double regular(const Dir&m)const{return inner_product(m.begin(),m.end(),m.begin(),0.)/ax;}
 static Stats projectDir(const Hit&a,const Dir&m){
  Stats v;for(int q=0;q<4;q++)if(m[q])for(int i=0;i<64;i++){v.g[i]+=m[q]*a[q].g[i];v.h[i]+=m[q]*m[q]*a[q].h[i];}
  return v;
 }
 double estimate(const Hit&a,const Dir&m)const{
  auto v=projectDir(a,m);double val=0;double add=(ridge+3*lambda)*regular(m);
  for(int i=0;i<64;i++)val+=v.g[i]*v.g[i]/(v.h[i]+add);
  return val;
 }
 double solve(Unit&u,const Hit&a,const Dir&m)const{
  auto v=projectDir(a,m);
  const double s=regular(m),h=lambda*s;
  double f[64][64]{},y0[64];Face out{};double gain=0;
  for(int i=0;i<64;i++){
   for(int j=0;j<=i;j++){
    int d=i^j;double w=i==j?v.h[i]+s*ridge+6*h:((d&(d-1))==0?-h:0.);
    for(int k=0;k<j;k++)w-=f[i][k]*f[j][k];
    f[i][j]=i==j?sqrt(max(w,1e-12)):w/f[j][j];
   }
   double x=v.g[i];for(int j=0;j<i;j++)x-=f[i][j]*y0[j];y0[i]=x/f[i][i];
  }
  for(int i=63;i>=0;i--){
   double x=y0[i];for(int j=i+1;j<64;j++)x-=f[j][i]*out[j];out[i]=x/f[i][i];
   gain+=out[i]*v.g[i];
  }
  u.weight=out;u.info=v.h;u.m=m;return gain;
 }
 int target=0;
 bool admissible(const Dir &m,int current)const{
  if(policy!=5)return true;
  int left[3]={26,22,22},n=0;
  for(const auto&u:units)if(u.id!=current){n++;for(int k=0;k<3;k++)left[k]-=u.m[k]!=0;}
  for(int k=0;k<3;k++){left[k]-=m[k]!=0;if(left[k]<0)return false;}
  return left[0]+left[1]+left[2]>=target-n-1;
 }
 double propose(Unit&u,const Hit&a,bool choose){
  if(!choose)return solve(u,a,u.m);
  vector<pair<double,Dir>> option;
  for(auto&m:directions)if(admissible(m,u.id))option.emplace_back(estimate(a,m),m);
  const int k=min(5,int(option.size()));partial_sort(option.begin(),option.begin()+k,option.end(),greater<>());
  double best=-1;
  for(int i=0;i<k;i++){
   Unit v=u;double g=solve(v,a,option[i].second);
   if(g>best){u=v;best=g;}
  }
  return best;
 }
 void greedy(int budget){
  set<int>taken;
  for(int j=0;j<budget;j++){
   late=j>=cap;diff();double best=-1;Unit u;
   for(int id:dict){
    Unit b;b.id=id;
    if(taken.count(id))continue;
    double g=propose(b,stats(id),true);
    if(g>best){best=g;u=b;}
   }
   req(u.id>=0,"budget");taken.insert(u.id);
   for(auto&z:u.weight)z=clamp(z*.85,-1.,1.);
   shift(u,1);units.push_back(u);
   cout<<"add "<<j+1<<" "<<u.id<<" "<<u.m[0]<<","<<u.m[1]<<","<<u.m[2]<<" "<<best<<"\n";
  }
 }
 void quantize(Unit&u){
  double best=1e50;int k0=0,z0=0;
  for(int step:{1,2,4,8,16}){
   if(step*max({abs(u.m[0]),abs(u.m[1]),abs(u.m[2]),abs(u.m[3])})>16)continue;
   for(int zero=(bits==4?0:128);zero<=(bits==4?15:128);zero++){
    double v0=0;
    for(int j=0;j<64;j++){
     double x=u.weight[j];double q=clamp(int(round(x/(step*tick)))+zero,0,(1<<bits)-1)-zero;
     v0+=pow(x-q*step*tick,2)*(u.info[j]+regular(u.m)*(ridge+lambda));
    }
    if(v0<best){best=v0;k0=step;z0=zero;}
   }
  }
  u.step=k0;u.zero=z0;
  for(int i=0;i<64;i++){
   u.q[i]=clamp(int(round(u.weight[i]/(k0*tick)))+z0,0,(1<<bits)-1);
   u.weight[i]=tick*u.value(i);
  }
 }
 void sweep(int side,bool change,bool quant){
  for(int i=0;i<(int)units.size();i++){
   int j0=side?int(units.size())-1-i:i;late=j0>=cap;auto&u=units[j0];
   diff();auto a=stats(u.id);Unit z=u;
   for(int t0=0;t0<4;t0++)for(int j=0;j<64;j++)a[t0].g[j]+=a[t0].h[j]*u.m[t0]*u.weight[j];
   propose(z,a,change);shift(u,-1);
   for(int j=0;j<64;j++)z.weight[j]=u.weight[j]+clamp(z.weight[j]-u.weight[j],-.75,.75);
   if(quant)quantize(z);
   shift(z,1);u=z;
  }
 }

};
int main(int argc,char**argv){
 req(argc==15,"folder f all stride n cap bits policy pool penalty balance passes init dest");
 Data d;d.id=stoi(argv[2]);int n=stoi(argv[5]);d.cap=stoi(argv[6]);d.bits=stoi(argv[7]);d.policy=stoi(argv[8]);d.lambda=stod(argv[10]);
 string init=argv[13],dest=argv[14];int passes=stoi(argv[12]);
 req(n>0&&n<=budget[d.id]&&d.cap>0&&d.cap<=n,"resource limit");
 d.target=n;d.read(argv[1],stoi(argv[3]),stoi(argv[4]),argv[9],stoi(argv[11]));
 if(init=="greedy")d.greedy(n);
 else if(init=="orig"){
  for(auto j:d.dict)if(kind[d.id][j]==2||kind[d.id][j]==4){
    Unit u;u.id=j;for(int k=0;k<d.ax;k++)u.m[k]=d.id==6?int(k==owner[d.id][j]):1;d.units.push_back(u);
  }
 }else{
  Bank base;base.read(init);req(n<=int(base.units.size()),"bad initial addresses");
  for(int j=0;j<n;j++){
   Unit u;u.id=base.units[j].id;u.m=base.units[j].m;
   if(d.policy==0){for(int k=0;k<d.ax;k++)u.m[k]=1;}
   d.units.push_back(u);
  }
 }
 req(int(d.units.size())==n,"length");
 for(int j=0;j<passes;j++)d.sweep(j%2,d.policy>0&&j%2==0,false);
 for(int k=0;k<n;k++){d.late=k>=d.cap;auto& u=d.units[k];d.shift(u,-1);d.quantize(u);d.shift(u,1);}
 d.sweep(0,false,true);d.sweep(1,false,true);d.save(dest);
}
