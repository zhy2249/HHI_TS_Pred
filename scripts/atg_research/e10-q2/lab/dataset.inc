#include "core3.hpp"
struct Stats{Face g{},h{};};
struct Case{string key;int dev=0,ra=0;double n=0,w=0;array<unsigned,4>cnt{},kept{};};
struct Data:Bank{
 vector<float>prior,wt,score,grad,hess;vector<uint8_t>key[160],t,y,short0;
 vector<int>dict;int policy=0,ax=3;double lambda=140,ridge=2.;vector<Dir>directions;
 bool late=false;
 void read(string folder,int all,int stride,string pool,int normalize){
  ax=numTask[id];ifstream f("metadata/bvi"+to_string(id)+".list");vector<Case>a;double masses[2]={},total=0;size_t samples=0;
  double per[4]{};
  for(Case r;f>>r.key>>r.dev>>r.ra;){
   for(int i=0;i<4;i++)f>>r.cnt[i]>>r.kept[i];
   if(!all&&r.dev)continue;
   r.n=accumulate(r.cnt.begin(),r.cnt.end(),0.0);
   if(!r.n)continue;
   r.w=clamp(sqrt(120000./r.n),.40,2.5);
   masses[r.ra]+=r.w*r.n;total+=r.n;
   samples+=accumulate(r.kept.begin(),r.kept.end(),0u);
   for(int i=0;i<ax;i++)per[i]+=r.w*r.cnt[i];
   a.push_back(r);
  }
  req(a.size()>80,"insufficient input");
  double scale[4],charge=0;
  for(int i=0;i<ax;i++){
   scale[i]=normalize?clamp(pow(total/(ax*per[i]),.5),.5,2.5):1.;charge+=scale[i]*per[i];
  }
  for(int j=0;j<W[id];j++){
   if(pool=="C"&&(kind[id][j]!=2&&kind[id][j]!=4))continue;
   if(pool=="plain"&&kind[id][j]==5)continue;
   if(pool!="full"&&isTrace[id][j])continue;
   if(pool=="local"&&kind[id][j]==0)continue;
   dict.push_back(j);key[j].reserve(samples/stride+16000);
  }
  for(auto&r:a){
   ifstream g(folder+"/"+r.key+"/g"+to_string(id)+".dat",ios::binary);
   req(bool(g),"file "+r.key);
   unsigned state=4106153u+int(r.n);int item=W[id]+8;
   vector<uint8_t>z(item*accumulate(r.kept.begin(),r.kept.end(),0u));
   req(bool(g.read((char*)z.data(),z.size())),"input");
   for(size_t i=0;i<z.size();i+=item){
    auto*x=z.data()+i;unsigned k=x[6];
    if(stride>1){state=1664525u*state+1013904223u;if((state>>16)%stride)continue;}
    unsigned raw=fetch(x+2);
    t.push_back(k);y.push_back(fetch(x)>>11);prior.push_back(float(log((2.*raw+1)/(1023.-2.*raw))));
    wt.push_back(float(r.w*total/(2*masses[r.ra])*stride*(double(r.cnt[k])/r.kept[k])*scale[k]*(masses[0]+masses[1])/charge));
    short0.push_back((x[7]&2)!=0);
    for(int j:dict)key[j].push_back((kind[id][j]==0&&!(x[7]&1))?255:x[8+j]);
   }
  }
  score.resize(t.size());grad.resize(t.size());hess.resize(t.size());
  for(int i=0;i<625;i++){
   int k=i,first=0,d=0,mx=0,lo=5,nz=0;Dir m{};
   for(int j=0;j<ax;j++){m[j]=k%5-2;k/=5;if(!first&&m[j])first=m[j];if(m[j])nz++;d=gcd(d,abs(m[j]));mx=max(mx,m[j]);lo=min(lo,m[j]);}
   if((ax==3&&i>=125)||d!=1||first<=0)continue;
   if(policy==0&&(lo!=1||mx!=1))continue;
   if(policy==1&&(lo<0||mx>1))continue;
   if(policy==3&&nz!=1)continue;
   if(policy==4&&lo<0)continue;
   if(policy==6 && ((id==2 && m[2]!=m[3]) || (id==3 && (m[0]!=m[1]||m[2]!=m[3]))))continue;
   if(policy==7 && m[0]!=m[2])continue;
   directions.push_back(m);
  }
  cout<<"events "<<t.size()<<" inputs "<<dict.size()<<" directions "<<directions.size()<<endl;
 }

