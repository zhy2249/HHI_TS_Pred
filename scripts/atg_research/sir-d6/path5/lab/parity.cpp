#include "parity.hpp"
using namespace parity5;
using namespace p5;
struct Choice{const char*label;int weights;unsigned kind;int min;int rank;};
constexpr Choice options[]={
 {"one",0,16,1,16},{"one2",0,32,1,16},{"inner",0,3,1,16},{"full1",0,19,1,16},{"full2",0,47,1,16},
 {"full1a",1,19,1,16},{"full2a",1,47,1,16},{"high",0,4032,1,16},{"both1",0,4051,1,16},{"both2",0,4079,1,16},
 {"both2a",1,4079,1,16},{"prune",0,19,4,16},{"four",0,19,4,4},{"single",0,19,4,1}};
struct Stat{int n=0,changed=0,root=0,poly=0;double cost=0;};
void task(const Meta&m,Fit&mat,bool train,string&result){
 auto words=marks::load(m);History prev;Candidates bags[2];
 constexpr int N=size(options);Stat scores[2][N]{};
 for(int lo=0,hi=0;lo<int(words.size());lo=hi){
  auto*w=&words[lo];int n=min(16,w->count()-w->position());hi=lo+n;
  assert(n>0&&hi<=int(words.size()));prev.get(w,n,lo,bags[0],bags[1]);int g=parity5::type(*w);unsigned y=truth(w,n);
  if(train){
   for(int d=0;d<2;d++){
    auto&v=bags[d];for(int j=0;j<v.n;j++){auto&k=v.edge[j];mat.f[d][g][k.type].see(k.unit,__builtin_parity(k.mask&y));}
   }
  }else for(int h=0;h<N;h++){
   auto&opt=options[h];auto&b=scores[w->inside()][h];
   b.n+=n;
   auto&v=bags[opt.weights];
   struct row{unsigned mask;int t;};row z[Candidates::Limit];int len=0;
   for(int j=0;j<v.n;j++){
    auto&a=v.edge[j];if(!(opt.kind&(1u<<a.type)))continue;
    int d=clamp(int(round(-ticks*mat.f[opt.weights][g][a.type].pred(a.unit))),-36,36);
    if(abs(d)>=opt.min)z[len++]={a.mask,d};
   }
   sort(z,z+len,[](auto&a,auto&b){return abs(a.t)==abs(b.t)?a.mask<b.mask:abs(a.t)>abs(b.t);});
   Basis basis;int r=0;
   for(int j=0;j<len&&r<opt.rank&&r<n;j++){
    auto&o=z[j];if(!basis.add(o.mask))continue;
    int bin=__builtin_parity(y&o.mask),q=table0[512][48+o.t];
    b.changed++;b.root+=__builtin_popcount(o.mask)==1;b.poly+=__builtin_popcount(o.mask)>2;
    b.cost+=1-price[q][bin];r++;
   }
   for(int k=0;k<n;k++)r+=basis.add(1u<<k);
   assert(r==n);
  }
  prev.commit(w,n,lo);
 }
 if(!train){
  ostringstream w;w<<setprecision(16);
  for(int t=0;t<2;t++)for(int j=0;j<N;j++){
   auto&r=scores[t][j];
   w<<m.id<<','<<j<<','<<options[j].label<<','<<6+t<<','<<r.n<<','<<r.changed<<','<<r.root<<','<<r.poly<<','<<r.cost<<'\n';
  }
  result=w.str();
 }
}
int main(){
 setup();Fit global{};
 for(string part:{"train","select"}){
  auto m=files(part);vector<Fit>fit(m.size());vector<string>r(m.size());
  #pragma omp parallel for num_threads(3) schedule(dynamic)
  for(size_t i=0;i<m.size();i++)task(m[i],part=="train"?fit[i]:global,part=="train",r[i]);
  if(part=="train"){
   ofstream w("path5/tables/parity_fit.csv");w<<"weighted,group,kind,n,g,h,gain\n";
   for(int u=0;u<2;u++)for(int g=0;g<8;g++)for(int k=0;k<12;k++){
    auto&a=global.f[u][g][k];for(auto&b:fit){auto&v=b.f[u][g][k];a.g+=v.g;a.h+=v.h;a.n+=v.n;}
    a.gain=clamp(a.g/(a.h+16.),-2.,2.);
    w<<u<<','<<g<<','<<k<<','<<a.n<<','<<a.g<<','<<a.h<<','<<a.gain<<'\n';
   }
  }else store5("parity","i,key,description,type,n,selected,singleton,higher,saved",r);
 }
}
