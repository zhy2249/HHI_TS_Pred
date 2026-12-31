#include <bits/stdc++.h>
#define JVET_BJUT_ATG_E10 3
#include "prefix.inc"
using namespace std;
using e10::oddsRow;
static void need(bool z){if(!z)throw runtime_error("check");}
using byte0=uint8_t;
struct Rule {
 int a[6]{},v[64]{},step=1,lo=0;
 vector<byte0> addr;
};
struct Item {int r,y; float w,s,z;};
struct G {float a=0,b=0;};
struct B {int col,cut;};
struct Tot {double a,b;};
constexpr double tick=0.6931471805599453/256;
constexpr int bias=2048;
static float prob[512][2*bias+1];
int grid(int x){return clamp(x+776,0,1536)>>4;}
static double nll[512][2],tar[512];
template<class T>vector<T> readall(const string&file,int n){
 vector<T>v(n);ifstream f(file,ios::binary);need(bool(f.read((char*)v.data(),n*sizeof(T))));return v;
}
int main(int argc,char**argv){
 need(argc==3);
 string f=argv[1],out=argv[2];
 ifstream par(f);
 string key;int kmax,ca,cb,ns,iters,quota;
 float soft;double ridge,smooth;
 need(bool(par>>key>>ca>>cb>>kmax>>ns>>iters>>quota>>soft>>ridge>>smooth));
 vector<B> ops;
 int col,cut;int count;par>>count;
 while(count--){need(bool(par>>col>>cut));ops.push_back({col,cut});}
 const int pool=ops.size();
 vector<Rule> table(kmax);
 if(quota<0)for(auto&t:table)for(int&v:t.a)need(bool(par>>v));
 int total,trn,D;ifstream info("models/n"+key);
 need(bool(info>>trn>>total>>D));
 auto X=readall<uint16_t>("models/data"+key,total*D);
 auto weights=readall<float>("models/w"+key,total);
 auto yt=readall<float>("models/teacher"+key,total);
 auto ft=readall<float>("models/finalteacher"+key,total);
 vector<Item>a;vector<int>rows;a.reserve(total);rows.reserve(total);int tr=0;
 for(int j=0;j<total;++j){
  int c=X[j*D+1];if(c<ca||c>=cb)continue;
  int r=X[j*D+2],y=X[j*D];
  a.push_back({r,y,weights[j],yt[j],ft[j]});rows.push_back(j*D+1);tr+=(j<trn);
 }
 int n=a.size();need(tr>0&&n>tr);ns=min(ns,tr);
 for(int i=0;i<512;++i){
   for(int d=-bias;d<=bias;d++)prob[i][d+bias]=1/(1+(511.5-i)/(i+.5)*exp(-tick*d));
   nll[i][1]=-log2((i+.5)/512);nll[i][0]=-log2((511.5-i)/512);
 }
 vector<int>sum(n,0);vector<G>grad(n);vector<float>target(n);
 auto setY=[&](bool all,float mix){
  for(int i=0;i<n;++i)target[i]=((all?a[i].z:a[i].s)-a[i].y)*mix+a[i].y;
 };
 auto assign=[&](Rule&t){
  t.addr.resize(n);
  auto p0=ops[t.a[0]],p1=ops[t.a[1]],p2=ops[t.a[2]],p3=ops[t.a[3]],p4=ops[t.a[4]],p5=ops[t.a[5]];
  for(int i=0;i<n;++i){
   auto p=&X[rows[i]];
   t.addr[i]=(p[p0.col]<=p0.cut)|((p[p1.col]<=p1.cut)<<1)|((p[p2.col]<=p2.cut)<<2)|((p[p3.col]<=p3.cut)<<3)|((p[p4.col]<=p4.cut)<<4)|((p[p5.col]<=p5.cut)<<5);
  }
 };
 auto fit=[&](Rule&t,int m,double rate,int scheme){
  Tot stats[64]{};
  for(int i=0;i<m;i++){
   int k=t.addr[i];auto&b=stats[k];auto&x=a[i];
   int z=sum[i]-t.v[k];sum[i]=z;
   double p=prob[x.r][clamp(z,-bias,bias)+bias];
   b.a+=x.w*(target[i]-p);b.b+=x.w*p*(1-p);
  }
  double tmp[64]{},scale=ridge;
  for(int iter=0;iter<5;iter++)for(int j=0;j<64;j++){
   double f=0;for(int bit=1;bit<64;bit*=2)f+=tmp[j^bit];
   tmp[j]=(stats[j].a+smooth*f)/(stats[j].b+scale+smooth*6);
  }
  for(double&v:tmp)v*=rate/tick;
  double err=1e300;
  auto consider=[&](int unit,int lo,int levels){
   int vals[64];double loss=0;
   for(int j=0;j<64;j++){
    vals[j]=lo+unit*clamp(int(lround((tmp[j]-lo)/unit)),0,levels-1);
    double e=vals[j]-tmp[j];loss+=(stats[j].b+scale+smooth*2)*e*e;
   }
   if(loss<err){err=loss;t.step=unit;t.lo=lo;copy(vals,vals+64,t.v);}
  };
  if(scheme==8)consider(1,-127,255);
  else if(scheme==3)for(int step:{2,4,8,16}) consider(step,-8*step,16);
  else{
   // Affine four-bit quantization. Fit the zero within the range of each table.
   for(int step:{1,2,4,8,16})for(int zero=0;zero<=15;++zero){
    int b=zero*step;
    if(b<=128&&15*step-b<=127)consider(step,-b,16);
   }
  }
  for(int i=0;i<m;i++)sum[i]+=t.v[t.addr[i]];
 };
 int prelim=0;par>>prelim;
 for(int a=0;a<prelim;a++){
  auto&t=table[a];for(auto&i:t.a)par>>i;for(auto&x:t.v)par>>x;assign(t);
  for(int i=0;i<tr;i++)sum[i]+=t.v[t.addr[i]];
 }
 int stride=ns;
 vector<byte0>flags;
 if(quota>=0){
  setY(false,soft);
  flags.resize(size_t(pool)*stride);
  vector<int>sample(ns);
  for(int i=0;i<ns;i++)sample[i]=int((2LL*i+1)*tr/(2LL*ns));
  for(int j=0;j<pool;j++){
   auto p=ops[j];auto b=flags.data()+j*stride;
   for(int i=0;i<ns;i++)b[i]=X[rows[sample[i]]+p.col]<=p.cut;
  }
  vector<int>count0(pool,0);int distinct=0;
  for(int rr=prelim;rr<kmax;rr++){
   Rule&t=table[rr];
   for(int j=0;j<ns;j++){
    int i=sample[j];auto x=a[i];auto p=prob[x.r][bias+clamp(sum[i],-bias,bias)];
    grad[j]={x.w*(target[i]-p),x.w*p*(1-p)};
   }
   fill(t.a,t.a+6,-1);
   vector<int> codes(ns,0);
   for(int l=0;l<6+iters;l++){
    int bit=l%6,mask=1<<bit,end=l<6?2*mask:64;
    int old=t.a[bit];if(old>=0){if(--count0[old]==0)--distinct;t.a[bit]=-1;for(int&k:codes)k&=~mask;}
    double mx=-1.e50;int sel=-1;
    for(int j=0;j<pool;j++){
     if(find(t.a,t.a+6,j)!=t.a+6)continue;
     if(!count0[j]&&distinct>=quota)continue;
     G accum[64]{};auto x=flags.data()+stride*j;
     for(int i=0;i<ns;i++){
      auto&u=accum[codes[i]+(x[i]<<bit)];u.a+=grad[i].a;u.b+=grad[i].b;
     }
     double sc=0;
     for(int k=0;k<end;k++){
      auto v=accum[k];sc+=v.a*v.a/(v.b+.7);
     }
     if(sc>mx){sel=j;mx=sc;}
    }
    need(sel>=0);t.a[bit]=sel;if(!count0[sel]++)++distinct;
    auto x=flags.data()+stride*sel;for(int i=0;i<ns;i++)codes[i]+=x[i]<<bit;
   }
   assign(t);fit(t,tr,.54,8);
  }
 }else for(auto&t:table)assign(t);
 ofstream log(out);
 auto restart=[&](float mix,int m,int scheme,int sweeps,double rate,bool initial){
  setY(!initial,mix);fill(sum.begin(),sum.end(),0);
  for(auto&t:table)fill(t.v,t.v+64,0);
  for(int pass=0;pass<sweeps;pass++){
   for(int j=0;j<kmax;++j)fit(table[pass&1?kmax-1-j:j],m,pass==0?.65:rate,pass==sweeps-1?scheme:8);
  }
 };
 int scheme,sweeps;float mix;double rate;
 while(par>>scheme>>sweeps>>mix>>rate){
  restart(mix,tr,scheme,sweeps,rate,true);
  double gain=0,sw=0;
  for(int i=tr;i<n;i++){
   int d=0;for(auto &t:table)d+=t.v[t.addr[i]];
   auto &x=a[i];int r2=oddsRow(x.r,grid(d));
   gain+=x.w*(nll[x.r][x.y]-nll[r2][x.y]);sw+=x.w;
  }
  log<<scheme<<" "<<sweeps<<" "<<mix<<" "<<rate<<" "<<setprecision(15)<<gain/sw<<" "<<tr<<" "<<n<<endl;
  restart(mix,n,scheme,sweeps,rate,false);
  for(auto&t:table){
   log<<t.step<<" "<<t.lo;
   for(int j:t.a)log<<" "<<ops[j].col<<" "<<ops[j].cut;
   for(int v:t.v)log<<" "<<(v-t.lo)/t.step;
   log<<"\n";
  }
  log.flush();
 }
}

