#include "trim.hpp"
#include "one.hpp"
#include "alternate.hpp"
using namespace d6;
struct Scalar{
 int32_t s[1362]{};
 void clear(){fill_n(s,1362,0);}
 inline int apply(int id,int q,int u){
  int a=min(q,511-q);
  int p=9;
  int k=64;while(k>=1&&a<k){p++;k>>=1;}
  int q0=s[id];
  auto rn=[](int n,int den){int v=(abs(n)+den/2)/den;return n<0?-v:v;};
  int lim=min(24,(a+3)/4);
  int c=q-clamp(rn(q0,1<<p),-lim,lim);
  s[id]=clamp(q0+rn((c-u)*1024-q0,1024),-32767,32767);
  return c;
 }
};
template<bool fold>void test(const Meta&m,ostream&out){
 Input a(m);Extra side(m);auto pos=readnode(nnfile(m.id));
 Path<false> full;fetch(full,fold?3:-1);
 alternate::Mirror<false,2> mirror(full);Scalar scal;
 Forecast<fold> real;real.load(".");
 uint64_t hash=0,before=0;
 int j=0,frames=0,words=0,cont=0,bins=0,writes=0,same=0,entry=0,end=0,ep=0,move=0,nz=0;
 double raw=0,prev=0,now=0;int high=0;
 for(size_t i=0;i<a.n;i++){
  auto e=a[i];auto&x=side[i];
  if(x.flag&32){assert(!real.hist.ongoing);real.reset();mirror.clear();scal.clear();frames++;}
  if(j<int(pos.size())&&pos[j].at==i){real.begin(pos[j]);mirror.set(pos[j]);j++;}
  bool inside=real.hist.ongoing;
  int y=e.y,q0=mirror.step(e,x,fold),expected=e.role==37?q0:scal.apply(e.c,q0,e.u);
  e.y^=1;int row=real.query(e,x);
  assert(row==expected&&real.row==q0);
  if(e.role!=37){assert(scal.s[e.c]==real.sum[e.c]);high=max(high,abs(scal.s[e.c]));}
  auto&f=real.word;
  if(!f.pass()){
   bins++;cont+=inside;
   if(f.kind==1){words+=!inside;entry+=!inside&&f.group!=31;end+=x.val[12]==7&&y;}
   if(fold&&f.kind==1&&y&&x.val[12]!=7)nz++;else writes++;
  }
  real.commit(y);
  for(int h=0;h<16;h++)assert(real.state.h[h]==mirror.h[h]);
  assert(real.hist.ongoing==mirror.status.open);move+=row!=q0;ep+=e.role==37&&row!=512;
  int u=e.role==37?512:e.u;
  raw+=price[u][y];prev+=price[q0][y];now+=price[row][y];
  hash=hash*11400714819323198485ULL+row;
  before=before*11400714819323198485ULL+q0;
 }
 assert(size_t(j)==pos.size()&&frames==m.frames&&!real.hist.ongoing);
 if(fold)assert(cont==nz);
 out<<m.id<<','<<(fold?"Fold16":"Drift16")<<','<<a.n<<','<<frames<<','<<bins<<','<<cont<<','<<words<<','<<entry<<','<<end<<','<<writes<<','<<ep<<','<<move<<','<<high<<','<<hash<<','<<before<<','<<raw<<','<<prev<<','<<now<<'\n';
}
int main(int argc,char**argv){
 assert(argc==2);string s=argv[1];setup();
 if(s=="bounds"){
  ofstream f("path6/tables/bounds.csv");f<<"id,base,shift,readout,hidden,dot,wideBytes\n";
  Path<false> z,q;fetch(z,3);fetch(q,-1);alternate::bounds<false,2>(z,"Fold16",f);alternate::bounds<false,2>(q,"Drift16",f);return 0;
 }
 auto a=files(s);vector<string>lines(a.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t j=0;j<a.size();j++){
  ostringstream w;w<<setprecision(16);
  test<false>(a[j],w);test<true>(a[j],w);lines[j]=w.str();if(j%8==0)cerr<<s<<' '<<j<<'\n';
 }
 report6("verify_"+s,"i,label,n,frames,active,continuations,positions,implicit,escapes,writes,ep,change,peak,digest,pre,raw,before,cost",lines);
}
