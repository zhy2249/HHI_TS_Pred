#include "modal10.hpp"
using namespace mode10;
namespace fit10 {
constexpr int nd=6;
struct Vector10{
 float d[nd];
 Vector10(const Row10&r){
  d[0]=1.f;d[1]=clamp(.5f*prior[r.u],-2.f,2.f);d[2]=clamp(2.f*(prior[r.r]-prior[r.u]),-2.f,2.f);
  d[3]=clamp(2.f*(prior[r.q]-prior[r.r]),-2.f,2.f);d[4]=clamp(.5f*prior[r.q],-2.f,2.f);d[5]=clamp(2.f*(prior[r.q]-prior[r.u]),-2.f,2.f);
 }
};
struct Param10{
 int k=-1,d=-1,active=0;double cv=0;float val[64]{};
 float operator()(const Row10&r)const{return k<0?0.f:val[r.f[k]]*Vector10(r).d[d];}
};
struct Stats10{
 double g[nd]{},h[nd]{};
 void put(float a,float b,const Vector10&v){
  for(int j=0;j<nd;j++){
   float m=v.d[j];g[j]+=a*m;h[j]+=b*m*m;
  }
 }
};
struct Map10{
 Stats10 table[nf][64][2]{};
 void add(const Row10&r,double corr){
  float p=1/(1+expf(-float(prior[r.q]+corr))),g=r.bit-p,h=p*(1-p);Vector10 v(r);
  for(int k=0;k<nf;k++)table[k][r.f[k]][r.seq%2].put(g,h,v);
 }
 Param10 best(int mode)const{
  Param10 z;
  for(int k=0;k<nf;k++){
   if(mode==1&&k>=48&&k<=60)continue;
   if(mode==2&&k)continue;
   if(mode==4&&k>7&&k!=49)continue;
   for(int d=0;d<(mode==3?1:nd);d++){
    double total=0;int use=0;Param10 tmp;tmp.k=k;tmp.d=d;
    for(int v=0;v<64;v++){
     auto&a=table[k][v][0];auto&b=table[k][v][1];
     double ga=a.g[d],gb=b.g[d],ha=a.h[d],hb=b.h[d];
     if(ha+hb<8.)continue;
     auto scale=[](double g,double h){return clamp(g/(h+24.),-.45,.45);};
     double da=scale(ga,ha),db=scale(gb,hb);double out=scale(ga+gb,ha+hb);
     total+=da*(gb-da*hb*.5)+db*(ga-db*ha*.5);use++;tmp.val[v]=float(.8*out);
    }
    if(total>z.cv){tmp.cv=total;tmp.active=use;z=tmp;}
   }
  }
  return z;
 }
};
inline vector<Row10> rows(string part,int k){
 auto f="path10/work/"+part+to_string(k)+".vec";
 struct stat sb;assert(!stat(f.c_str(),&sb)&&sb.st_size%sizeof(Row10)==0);
 return get7<Row10>(f,sb.st_size/sizeof(Row10));
}
constexpr int L=6;
void go(int k,ostream&log,ostream&res,int mode0,int mode1){
 const auto v=rows("train",k);
 Param10 pars[5][L]{};
 vector<float> pred(v.size(),0);
 {
  auto fit=make_unique<Map10>();
  for(auto&r:v)fit->add(r,0);
  for(int m=mode0;m<mode1;m++)pars[m][0]=fit->best(m);
 }
 for(int m=mode0;m<mode1;m++){
  fill(pred.begin(),pred.end(),0);
  for(int h=1;h<L;h++){
   if(pars[m][h-1].k<0)break;
   auto fit=make_unique<Map10>();
   for(size_t i=0;i<v.size();i++){
    auto&r=v[i];pred[i]+=pars[m][h-1](r);fit->add(r,pred[i]);
   }
   pars[m][h]=fit->best(m);
  }
  for(int h=0;h<L;h++){
   auto&o=pars[m][h];log<<k<<','<<m<<','<<h<<','<<o.k<<','<<(o.k<0?"stop":id10[o.k])<<','<<o.d<<','<<o.active<<','<<o.cv<<'\n';
  }
 }
 const auto w=rows("select",k);
 double data[140][5][L]{};
 int n[140]{};
 for(auto&r:w){
  n[r.source]++;
  double p=pval(r.q);
  for(int m=mode0;m<mode1;m++){
   double f=0;
   for(int h=0;h<L;h++){
    f+=pars[m][h](r);
    if(f)data[r.source][m][h]+=(r.bit*f-log1p(p*expm1(f)))/M_LN2;
   }
  }
 }
 for(int a=0;a<140;a++)if(n[a])for(int m=mode0;m<mode1;m++)for(int h=0;h<L;h++)res<<a<<','<<k<<','<<m<<','<<h<<','<<n[a]<<','<<data[a][m][h]<<'\n';
}
}
int main(int argc,char**argv){
 setup();assert(argc==3);int start=atoi(argv[1]),end=atoi(argv[2]);assert(0<=start&&end<=5);
 vector<string>stats(nt),test(nt);double t=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<nt;k++)if(k!=37&&k!=38){
  ostringstream tr,sel;sel<<setprecision(12);fit10::go(k,tr,sel,start,end);stats[k]=tr.str();test[k]=sel.str();
  cerr<<k<<' '<<omp_get_wtime()-t<<'\n';
 }
 for(int i=0;i<2;i++){
  string s=i?"i,t,m,step,n,bits\n":"t,m,step,k,key,d,n,cv\n";
  for(auto&v:i?test:stats)s+=v;
  p5::save5("path10/tables/"+string(i?"pursue":"taps")+argv[1]+".csv",s.data(),s.size());
 }
}
