#include "common.hpp"
struct Stats{Face g{},h{};};
struct Case{string key;int dev,ra,n,source;double w;};
struct Data{
 vector<float> prior,wt,score,grad,hess;
 vector<uint8_t> key[144],t,y;
 vector<int> dict;int bank=0,policy=0;double lambda=180.,ridge=2.;vector<Dir>directions;
 vector<Unit>units;
 void read(string folder,int all,int stride,string allowed){
  ifstream f("metadata/bvi.list");vector<Case> a;double mass[2]={};int total=0;
  for(Case q;f>>q.key>>q.dev>>q.ra>>q.n>>q.source;){
   if(!all&&q.dev)continue;
   q.w=clamp(sqrt(75000./q.n),.45,2.5);mass[q.ra]+=q.n*q.w;total+=q.n;a.push_back(q);
  }
  req(a.size()==(all?137:102),"fold");
  for(int id=0;id<144;id++)if(secondary[id]==bank){
    if(allowed=="C"&&id<88)continue;
    if(allowed=="fast"&&trail[id])continue;
    dict.push_back(id);key[id].reserve(total/stride*6/10+10000);
  }
  for(auto&q:a){
   auto w=float(q.w*total/(2*mass[q.ra])*stride);
   ifstream g(folder+"/"+q.key+"/n1.dat",ios::binary);req(bool(g),"dataset missing");
   size_t offset=t.size();vector<Wire>buf(8192);
   unsigned state=900047u+q.source*48623u+q.n;int counter=0;
   for(int j0=0;j0<q.n;j0+=8192){
    int count=min(q.n-j0,8192);
    req(bool(g.read((char*)buf.data(),count*sizeof(Wire))),"truncated data");
    for(int i=0;i<count;i++){
      auto&r=buf[i];int u=task(r.code&2047);if((u!=0)!=bank)continue;
      if(stride>1){state=1664525u*state+1013904223u;if((state>>16)%stride!=0)continue;}
      prior.push_back(float(log((2.*r.raw+1)/(1023.-2.*r.raw))));
      t.push_back(u?u-1:0);y.push_back(r.code>>11);wt.push_back(w);
      for(int id:dict)key[id].push_back(r.addr[slot[id]]);
      counter++;
    }
   }
   req(g.peek()==EOF&&t.size()==offset+counter,"size");
  }
  score.resize(t.size());grad.resize(t.size());hess.resize(t.size());
  if(!bank||policy==0)directions={bank?Dir{1,1,1}:Dir{1,0,0}};
  else{
    int r=policy==1?1:2;
    for(int i=0;i<=r;i++)for(int j=-r;j<=r;j++)for(int k=-r;k<=r;k++){
     if(i==0&&(j<0||(!j&&k<=0)))continue;
     if(gcd(i,gcd(abs(j),abs(k)))!=1)continue;
     if(policy==1&&(j<0||k<0))continue;
     if(policy==3&&i*i+j*j+k*k!=1)continue;
     if(policy==4&&min({i,j,k})<0)continue;
     directions.push_back({i,j,k});
    }
  }
  cout<<"events "<<t.size()<<" tables "<<dict.size()<<" directions "<<directions.size()<<endl;
 }
 size_t n()const{return y.size();}
 void diff(){
  for(size_t i=0;i<n();i++){
   float p=1.f/(1.f+expf(-(prior[i]+score[i])));
   grad[i]=(y[i]-p)*wt[i];hess[i]=wt[i]*p*(1.f-p);
  }
 }
 void shift(const Unit&u,double factor){
  auto&k=key[u.id];req(k.size()==n(),"unknown field");
  float d[3][256]={};
  for(int i=0;i<3;i++)for(int j=0;j<64;j++)d[i][j]=float(u.m[i]*u.weight[j]*factor);
  for(size_t i=0;i<n();i++)score[i]+=d[t[i]][k[i]];
 }
 using Hit=array<Stats,3>;
 Hit stats(int id){
  Hit a{};auto&k=key[id];
  for(size_t i=0;i<n();i++){
   unsigned c=k[i];if(c==255)continue;
   auto&z=a[t[i]];z.g[c]+=grad[i];z.h[c]+=hess[i];
  }
  return a;
 }
 double regular(const Dir&m)const{return bank?(m[0]*m[0]+m[1]*m[1]+m[2]*m[2])/3.:1.;}
 static Stats projectDir(const Hit&a,const Dir&m){
  Stats v;for(int q=0;q<3;q++)if(m[q])for(int i=0;i<64;i++){v.g[i]+=m[q]*a[q].g[i];v.h[i]+=m[q]*m[q]*a[q].h[i];}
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
 double propose(Unit&u,const Hit&a,bool choose){
  if(!choose)return solve(u,a,u.m);
  vector<pair<double,Dir>> option;
  for(auto&m:directions)option.emplace_back(estimate(a,m),m);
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
   diff();double best=-1;Unit u;
   for(int id:dict){
    Hit a=stats(id);Unit b;b.id=id;
    if(taken.count(id))continue;
    double g=propose(b,a,true);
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
   if(step*max({abs(u.m[0]),abs(u.m[1]),abs(u.m[2])})>16)continue;
   for(int zero=0;zero<16;zero++){
    double v0=0;
    for(int j=0;j<64;j++){
     double x=u.weight[j];double q=clamp(int(round(x/(step*tick)))+zero,0,15)-zero;
     v0+=pow(x-q*step*tick,2)*(u.info[j]+regular(u.m)*(ridge+lambda));
    }
    if(v0<best){best=v0;k0=step;z0=zero;}
   }
  }
  u.step=k0;u.zero=z0;
  for(int i=0;i<64;i++){
   u.q[i]=clamp(int(round(u.weight[i]/(k0*tick)))+z0,0,15);
   u.weight[i]=tick*u.value(i);
  }
 }
 void sweep(int side,bool change,bool quant){
  for(int i=0;i<(int)units.size();i++){
   auto&u=units[side?int(units.size())-1-i:i];
   diff();auto a=stats(u.id);Unit z=u;
   for(int t0=0;t0<3;t0++)for(int j=0;j<64;j++)a[t0].g[j]+=a[t0].h[j]*u.m[t0]*u.weight[j];
   propose(z,a,change);shift(u,-1);
   for(int j=0;j<64;j++)z.weight[j]=u.weight[j]+clamp(z.weight[j]-u.weight[j],-.75,.75);
   if(quant)quantize(z);
   shift(z,1);u=z;
  }
 }
 void save(string path){
  ofstream f(path);f<<units.size()<<"\n";
  for(auto&u:units)u.save(f);
  req(bool(f),"write");
 }
};
int main(int argc,char**argv){
 req(argc==11,"root bank all stride budget policy pool smooth seed output");
 Data d;d.bank=stoi(argv[2]);d.policy=stoi(argv[6]);d.lambda=stod(argv[8]);int n=stoi(argv[5]);string seed=argv[9],out=argv[10];
 d.read(argv[1],stoi(argv[3]),stoi(argv[4]),argv[7]);
 if(seed=="greedy")d.greedy(n);
 else if(seed=="base"){
  int j=d.bank?118:88;req(n<=(d.bank?26:30),"base size");
  for(int k=0;k<n;k++){Unit u;u.id=j+k;u.m=d.bank?Dir{1,1,1}:Dir{1,0,0};d.units.push_back(u);}
 }else{
  auto x=load(seed);req(int(x.size())>=n,"seed too small");
  for(int k=0;k<n;k++){Unit u;u.id=x[k].id;u.m=x[k].m;d.units.push_back(u);}
 }
 req(int(d.units.size())==n,"size");
 for(int s=0;s<6;s++){
  d.sweep(s%2,d.policy!=0&&d.bank&&(s==0||s==2||s==4),false);
  cout<<"pass "<<s<<endl;
 }
 for(auto&u:d.units){d.shift(u,-1);d.quantize(u);d.shift(u,1);}
 d.sweep(0,false,true);d.sweep(1,false,true);d.save(out);
}
