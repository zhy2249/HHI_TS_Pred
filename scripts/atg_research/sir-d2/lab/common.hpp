#pragma once
#include "data.hpp"
using U=uint8_t;
constexpr double unit=.6931471805599453094/64.;
constexpr int MAXD=6, FMAX=256;
struct Cost{
 int raw,truth,t,old;
 const U*a;
 Cost(const U*x):raw(word(x)&511),truth((word(x)>>9)&1),t(word(x)>>10),old(int16_t(word(x+2))),a(x+4){}
};
constexpr int cuts[]={8,16,24,32,48,64,80,96,128,160,192,224,256,288,320,352,384,416,448,464,480,496,504};
constexpr int extra=sizeof(cuts)/sizeof(int)+6;
inline int nf(int g){return width[g]*7+extra;}
inline int feat(const Cost&x,int g,int i){
 int w=width[g];
 if(i<6*w){int v=x.a[i/6];return v!=255&&(v>>(i%6)&1);}
 if(i<7*w)return x.a[i-6*w]!=255;
 int k=i-7*w;
 if(k<4)return x.t==k;
 if(k<6)return (x.t>>(k-4))&1;
 return x.raw<cuts[k-6];
}
struct Slice{int g,id,n,train,ra;double weight[4];};
vector<Slice> parts(char r,int g){
 string path="meta/";path+=r;ifstream f(path+".txt");vector<Slice>v;
 for(Slice a;f>>a.g>>a.id>>a.n>>a.train>>a.ra;){
  for(double&u:a.weight)f>>u;
  if(a.g==g)v.push_back(a);
 }
 assert(v.size());return v;
}
double entropy[512][2],prior[512];int odds[97][512];
void init(){
 for(int r=0;r<512;r++){
  double p=(r+.5)/512;
  entropy[r][0]=-log2(1-p);entropy[r][1]=-log2(p);prior[r]=log(p/(1-p));
  for(int j=0;j<97;j++)odds[j][r]=e10::oddsRow(r,j);
 }
}
inline int row(int raw,int s){return odds[clamp(s+194,0,384)>>2][raw];}
inline int sc(int s){return clamp(s+194,0,384)/4-48;}
inline float sigmoid(float z){return 1.f/(1.f+expf(-z));}
struct Sample{
 int g;
 vector<float> wt,base,y,real;
 vector<U> role;vector<unsigned short> raw;vector<short> teacher;
 vector<vector<U>>x;vector<int> used;
 vector<float>pred,grad,hes;
 size_t size()const{return y.size();}
 void read(int group,int cap,float mix,bool all,int seed=12275){
  g=group;auto v=parts('b',g);string path="work/b"+to_string(g)+".data";File data(path);
  int num=0;
  for(auto&q:v)if(q.train||all)num+=q.n;
  mt19937 rg(seed+g*11);x.resize(nf(g));int len=width[g]+4;
  vector<int> cfg;double mass[2]{},avg0=0;
  for(auto&q:v){
   auto*a=data.next(size_t(q.n)*len);
   if(!q.train&&!all)continue;
   double nv=0;
   for(int i=0;i<q.n;i++)nv+=q.weight[word(a+i*len)>>10];
   float scale=clamp(sqrt(120000./nv),.35,2.7);
   for(int i=0;i<q.n;i++){
    if(num>cap&&uint64_t(rg())*num>=(uint64_t(cap)<<32))continue;
    Cost z(a+i*len);assert(z.t<4);
    wt.push_back(q.weight[z.t]*scale);
    cfg.push_back(q.ra);mass[q.ra]+=wt.back();
    float value=(row(z.raw,z.old)+.5f)/512;
    y.push_back(value+mix*(float(z.truth)-value));
    real.push_back(z.truth);base.push_back(prior[z.raw]);role.push_back(z.t);
    raw.push_back(z.raw);teacher.push_back(z.old);
    for(int j=0;j<nf(g);j++)x[j].push_back(feat(z,g,j));
   }
  }
  assert(data.end());assert(y.size());
  for(int i=0;i<int(y.size());i++){wt[i]*=float(y.size()/(2*mass[cfg[i]]));avg0+=wt[i];}
  assert(abs(avg0-double(y.size()))<.01*y.size());
  for(int i=0;i<nf(g);i++){
   if(count(x[i].begin(),x[i].end(),U(1))==0||count(x[i].begin(),x[i].end(),U(0))==0)continue;
   bool dup=false;for(int j:used)if(x[i]==x[j]){dup=true;break;}
   if(!dup)used.push_back(i);
  }
  grad.resize(y.size());hes.resize(y.size());pred=base;
 }
 void refresh(){
  for(size_t i=0;i<size();i++){float v=sigmoid(pred[i]);grad[i]=(y[i]-v)*wt[i];hes[i]=wt[i]*v*(1-v);}
 }
};
struct Term{
 int depth=0,p[MAXD]{};float w[64]{},info[64]{};
 vector<U> addr;int size()const{return 1<<depth;}
 void map(const Sample&d){
  addr.assign(d.size(),0);
  for(int a=0;a<depth;a++)for(size_t i=0;i<d.size();i++)addr[i]|=d.x[p[a]][i]<<a;
 }
 int key(const Cost&c,int g)const{
  int k=0;for(int j=0;j<depth;j++)k|=(feat(c,g,p[j])<<j);return k;
 }
 void shift(Sample&d,int s=1)const{
  for(size_t i=0;i<d.size();i++)d.pred[i]+=s*w[addr[i]];
 }
};
struct Group{int g=0;vector<Term> terms;float bias=0;};
using Model=array<Group,20>;
void save(const string&name,const Model&m){
 ofstream f("models/"+name+".txt");f<<setprecision(10);
 for(const auto&g:m)if(g.terms.size()){
  f<<g.g<<' '<<g.terms.size()<<' '<<g.bias<<'\n';
  for(auto&v:g.terms){
   f<<v.depth;
   for(int i=0;i<v.depth;i++)f<<' '<<v.p[i];
   for(int i=0;i<v.size();i++)f<<' '<<v.w[i];
   for(int i=0;i<v.size();i++)f<<' '<<v.info[i];
   f<<'\n';
  }
 }
 assert(f);
}
Model loadM(const string&name){
 ifstream f("models/"+name+".txt");assert(f);Model m{};
 int n,g;
 while(f>>g>>n){
  auto&a=m[g];a.g=g;f>>a.bias;a.terms.resize(n);
  for(auto&v:a.terms){
   f>>v.depth;assert(v.depth>0&&v.depth<=6);
   for(int i=0;i<v.depth;i++){f>>v.p[i];assert(v.p[i]<nf(g));}
   for(int i=0;i<v.size();i++)f>>v.w[i];
   for(int i=0;i<v.size();i++)f>>v.info[i];
   assert(f);
  }
 }
 return m;
}
const int plan[][20]={
 {8,6,6,6,6,6,4,6,4,5,6,3,0,3,5,4,2,3,2,5},
 {14,12,12,10,10,10,6,10,6,8,9,6,0,4,8,6,3,6,4,8},
 {22,18,19,16,16,16,8,16,9,13,13,11,0,6,12,10,4,10,7,12},
 {30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18}
};

