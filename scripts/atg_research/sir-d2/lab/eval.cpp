#include "common.hpp"
struct Action{
 int depth,flip,p[6],w[64]{};
 inline int val(const uint8_t*bits)const{
  int c=0;for(int k=0;k<depth;k++)c|=int(bits[p[k]])<<k;
  return w[c^flip];
 }
};
struct Plan{string tag;int bias[20]{};vector<Action>terms[20];
 void read(const string&key){
  tag=key;ifstream f("models/"+key+".eval");int b,n;
  while(f>>b>>n){f>>bias[b];for(int i=0;i<n;i++){
   Action a{};f>>a.depth>>a.flip;
   for(int j=0;j<a.depth;j++){f>>a.p[j];assert(a.p[j]>=0&&a.p[j]<nf(b));}
   for(int j=0;j<(1<<a.depth);j++)f>>a.w[j];
   assert(f);terms[b].push_back(a);
  }}
 }
};
struct Acc{
 double num=0,base=0,old=0,val=0,excess=0,ss=0,matched=0;
 int n=0,reads=0;
 void add(int raw,int truth,int priorrow,int r,double weight,int used){
  n++;num+=weight;reads+=used;
  double p=(priorrow+.5)/512;
  base+=entropy[raw][truth]*weight;old+=entropy[priorrow][truth]*weight;val+=entropy[r][truth]*weight;
  excess+=weight*((entropy[r][0]-entropy[priorrow][0])*(1-p)+(entropy[r][1]-entropy[priorrow][1])*p);
  matched+=weight*(priorrow==r);ss+=weight*(priorrow-r)*(priorrow-r);
 }
};
int main(int argc,char**argv){
 assert(argc>=4);init();
 vector<Plan> models(argc-3);
 for(int i=3;i<argc;i++)models[i-3].read(argv[i]);
 char src=argv[1][0]=='v'?'v':'b';
 ofstream out(string("tables/")+argv[2]+".csv");out<<setprecision(15)<<"method,group,case_id,n,pop,base,old,new,kl,ss,exact,reads\n";
 for(int g=0;g<20;g++)if(g!=12){
  File file(string("work/")+src+to_string(g)+".data");
  auto spl=parts(src,g);int len=width[g]+4;int pass=0;
  vector<int>id0;vector<int>active;
  for(int i=0;i<int(models.size());i++)if(!models[i].terms[g].empty())active.push_back(i);
  U bits[256]{};
  for(auto&v:spl){
   auto*p=file.next(size_t(v.n)*len);
   if((src=='b'&&v.train)||!active.size())continue;
   vector<Acc> all(models.size());
   for(int i=0;i<v.n;i++){
    Cost z(p+i*len);
    for(int j=0;j<nf(g);j++)bits[j]=feat(z,g,j);
    int count0=0;for(int k=0;k<width[g];k++)count0+=z.a[k]!=255;
    int old=row(z.raw,z.old);
    for(int k:active){
     auto&m=models[k];int d=m.bias[g];
     for(const auto&a:m.terms[g])d+=a.val(bits);
     all[k].add(z.raw,z.truth,old,row(z.raw,d),v.weight[z.t],count0);
    }
   }
   for(int k:active){
    auto&r=all[k];out<<models[k].tag<<','<<g<<','<<v.id<<','<<r.n<<','<<r.num<<','<<r.base<<','<<r.old<<','<<r.val<<','<<r.excess<<','<<r.ss<<','<<r.matched<<','<<r.reads<<'\n';
   }
   ++pass;
  }
  assert(file.end());cerr<<g<<" slices "<<pass<<endl;
 }
}
