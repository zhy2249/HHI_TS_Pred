#include "dual_int.hpp"
#include "view9.hpp"
using namespace future9;
void install(Actors&u,string name,int k){
 int bits=k==16?4:k==64?6:8;
 auto v=get7<U>("path9/work/"+name+".pal",2*k+bits*Keep*2);
 v.push_back(0);auto ptr=v.data()+2*k;
 fill_n(u.net.alpha,Keep*8,U(0));
 for(int j=0;j<Keep*Len;j++){
  int off=j*bits/8;
  int a=((ptr[off]+256*ptr[off+1])>>(j*bits%8))&(k-1);assert(v[a]<15);
  u.net.alpha[j>>1]|=v[a]<<(4*(j&1));u.net.terms[baseWrite*Len+j]=v[k+a];
 }
}
int main(int argc,char**argv){
 setup();assert(argc==2);string key=argv[1];auto list=files("select");
 vector<string>names;vector<Device>profiles;profiles.reserve(32);
 for(int k=0;k<8;k++){
  for(int j:{4,6}){
   if(key=="project"&&j!=6)continue;
   for(int amp:{-1,0,128}){
    if(amp!=128&&(k==0||j==4))continue;
    string q="D16_"+to_string(k)+"_"+to_string(j);
    names.push_back(q+"_"+to_string(amp));auto&p=profiles.emplace_back();p.boot(".","path9/work/"+q+".int",amp==-1?0:k,amp==-1?128:amp);
   }
  }
 }
 assert(!names.empty());vector<string>out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int b=0;b<int(list.size());b++){
  auto&m=list[b];Input x(m);Extra z(m);auto events=node5::readnode(node5::nnfile(m.id));
  ostringstream s;s<<setprecision(16);
  vector<uint16_t>baseline(x.n);
  for(int a=-1;a<int(names.size());a++){
   Actors base;Device trial;
   if(a<0)base.load(".");else trial=profiles[a];
   auto eval=[&](auto&t){
   double cost=0,delta=0,sub[3]{};int j=0,n=0;uint64_t dig=0;
   for(size_t i=0;i<x.n;i++){
    auto e=x[i];auto&w=z[i];if(w.flag&32)t.reset();
    if(j<int(events.size())&&events[j].at==i)t.begin(events[j++]);
    int y=e.y;e.y^=1;int r=t.query(e,w);t.commit(y);
    if(a<0)baseline[i]=r;
    double d=price[baseline[i]][y]-price[r][y];
    if(!t.word.pass())sub[t.word.kind]+=d;
    cost+=price[r][y];delta+=d;n+=r!=baseline[i];dig=dig*11400714819323198485ULL+r;
   }
   assert(j==int(events.size()));s<<m.id<<','<<(a<0?"base":names[a])<<','<<x.n<<','<<cost<<','<<delta<<','<<sub[0]<<','<<sub[1]<<','<<sub[2]<<','<<n<<','<<dig<<'\n';
   };if(a<0)eval(base);else eval(trial);
  }
  if(b%6==0)cerr<<b<<' '<<omp_get_wtime()<<'\n';
  out[b]=s.str();
 }
 ofstream out0("path9/tables/"+key+"_test.csv");out0<<"i,model,n,cost,bits,control,coeff,ep,change,hash\n";for(auto&s:out)out0<<s;
}
