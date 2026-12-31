#include "sim.h"
constexpr int cap=4096;
struct Sample{
 uint16_t r,m;
 uint8_t y,j,flags[(maxtest+7)/8];
 int x(int i)const{return flags[i>>3]>>(i&7)&1;}
};
int total[32][12]{};
vector<Sample> data_g[20];
double expansion[32][20]{},factor[32][12]{};
bool ra[32];
mt19937 gen(19013);
int nsets=0;
void collect(){
 string path,cfg;
 ifstream lis("../metadata/train.lst");
 while(lis>>path>>cfg){
  int j=nsets++;ensure(j<32,"partition");ra[j]=cfg=="RA";
  int count[20]{};int base[20];for(int g=0;g<20;g++)base[g]=data_g[g].size();
  parse(path,[&](const Ev&e){
   if(e.g>=20||!sizes[e.g])return;
   for(int h=1;h<=11;h++)total[j][h]+=e.enabled(h);
   auto&vec=data_g[e.g];int i=count[e.g]++;
   if(i<cap)vec.emplace_back();
   else{i=uniform_int_distribution<int>(0,i)(gen);if(i>=cap)return;}
   auto&w=vec[base[e.g]+i];w.j=j;w.r=e.r;w.m=e.m;w.y=e.y;
   memcpy(w.flags,e.bits,(sizes[e.g]+7)/8);
  });
  for(int g=0;g<20;g++) expansion[j][g]=max(1.,count[g]/double(cap));
 }
 ensure(nsets==32,"need exactly 32 fit records");
 ofstream wt("../tables/weights.csv");wt<<"module,case_index,config,eligible,weight\n"<<setprecision(14);
 for(int h=1;h<=11;h++){
  double norm[2]={};int n=0;
  for(int j=0;j<nsets;j++){
   int t=total[j][h];factor[j][h]=t?clamp(sqrt(400000./t),.4,3.):0;
   norm[ra[j]]+=factor[j][h]*t;n+=t;
  }
  for(int j=0;j<nsets;j++){
   factor[j][h]*=.5*n/norm[ra[j]];wt<<h<<','<<j<<','<<(ra[j]?"RA":"LB")<<','<<total[j][h]<<','<<factor[j][h]<<'\n';
  }
 }
}
struct Cell{
 double g=0,h=0;
 double merit()const{return g*g/(h+12.);}
};
void fit(int h,int g,ofstream&out){
 vector<int> feat;
 for(unsigned i=0;i<sizes[g];i++)if(!tag[g][i]||tag[g][i]==h)feat.push_back(i);
 int num=0;
 vector<Table>model;
 vector<const Sample*>pool;
 for(auto &s:data_g[g])if(s.m&(1<<h))pool.push_back(&s);
 int n=pool.size();
 vector<vector<uint8_t>> cols(feat.size(),vector<uint8_t>(n));vector<int> scores(n);
 for(unsigned b=0;b<feat.size();b++)for(int i=0;i<n;i++)cols[b][i]=pool[i]->x(feat[b]);
 vector<double>gr(n),he(n);vector<int>idx(n);
 for(int round=0;round<min(12,caps[g][1]) && n>=400;round++){
  array<Cell,32> sum{};
  for(int i=0;i<n;i++){
   const auto&s=*pool[i];idx[i]=0;
   double p=1./(1.+(1023.-2*s.r)/(1.+2*s.r)*exp(-unit*scores[i]));
   double w=(s.m&1)&&round>=caps[g][0]?0:factor[s.j][h]*expansion[s.j][g];
   gr[i]=w*(s.y-p);he[i]=w*p*(1-p);sum[0].g+=gr[i];sum[0].h+=he[i];
  }
  Table t;
  for(int lev=0;lev<5;lev++){
   int best=-1;double gain=6.;int width=1<<lev;
   for(unsigned b=0;b<feat.size();b++){
    if(!lev && tag[g][feat[b]]!=h)continue;
    if(find(t.ix,t.ix+lev,feat[b])!=t.ix+lev)continue;
    Cell high[16]{};const auto&f=cols[b];
    for(int i=0;i<n;i++){
     auto &s=high[idx[i]];s.g+=f[i]*gr[i];s.h+=f[i]*he[i];
    }
    double value=0;
    for(int j=0;j<width;j++){
     const auto u=high[j];const auto v=sum[j];
     value+=u.merit()+Cell{v.g-u.g,v.h-u.h}.merit()-v.merit();
    }
    if(value>gain){gain=value;best=b;}
   }
   if(best<0)break;
   t.ix[lev]=feat[best];t.sz++;sum={};
   for(int i=0;i<n;i++){
    idx[i]|=int(cols[best][i])<<lev;auto& s=sum[idx[i]];s.g+=gr[i];s.h+=he[i];
   }
  }
  if(!t.sz)break;
  int nonzero=0;
  for(int j=0;j<(1<<t.sz);j++)nonzero|=t.val[j]=clamp(int(roundf(.55*sum[j].g/(sum[j].h+12)/unit)),-96,96);
  if(!nonzero)break;
  for(int i=0;i<n;i++)scores[i]+=t.val[idx[i]];
  model.push_back(t);num++;
 }
 out<<g<<" "<<num<<"\n";
 for(auto&t:model){
  out<<t.sz;for(int j=0;j<t.sz;j++)out<<" "<<t.ix[j];
  for(int j=0;j<(1<<t.sz);j++)out<<" "<<t.val[j];
  out<<"\n";
 }
}
int main(){
 collect();
 for(int h=1;h<=11;h++){
  ofstream out("../models/"+to_string(h)+".txt");
  for(int g=0;g<20;g++)fit(h,g,out);
  cout<<"trained "<<h<<"\n"<<flush;
 }
}
