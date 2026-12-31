#include "select16.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
constexpr int family[37]={0,0,0,0,2,2,2,5,5,5,3,3,3,4,4,4,4,1,1,1,6,6,6,6,7,7,7,7,6,8,8,8,7,8,8,7,6};
struct Data16{
 Meta m;Input x;Extra s;Prepared a;vector<Spot>nodes;
 Data16(const Meta&l):m(l),x(l),s(l),nodes(node5::readnode(node5::nnfile(m.id))){
  ostringstream path;path<<"path4/work/signs/"<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";a.load12(path.str(),x,s);
 }
};
struct Budget{
 double orig=0,base=0,nominal=0,truth=0,js=0,kl=0;
 int n=0,diff=0;
 void add(int y,int u,int a,int q,int c){
  orig+=price[u][y];base+=price[a][y];
  nominal+=price[q][y];truth+=price[c][y];n++;diff+=a!=u;
  double p=prob4(q),r=prob4(c);
  kl+=(1-p)*(price[c][0]-price[q][0])+p*(price[c][1]-price[q][1]);
  js+=(p-r)*(p-r);
 }
 void emit(ostream&o)const{
  o<<','<<n<<','<<diff<<','<<orig<<','<<base<<','<<nominal<<','<<truth<<','<<kl<<','<<js;
 }
};
template<bool Tiny>void play(const Data16&d,int f,int sample,vector<uint16_t>&ref,ostream&out){
 Arc<Tiny>p;p.prepare(".");
 size_t k=0,j=0;int frames=0;Budget g[10];uint64_t digest=0;
 for(size_t n=0;n<d.x.n;n++){
  auto e=d.x[n];int y=e.y;e.y^=1;auto&u=d.s[n];
  if(u.flag&32){frames++;p.reset();}
  if(k<d.nodes.size()&&d.nodes[k].at==n)p.begin(d.nodes[k++]);
  if(e.role==37&&(u.line==4160||u.line==4648))d.a.v.at(j++).feed(p);
  int raw=e.u,r=e.r,group=e.role==37?9:family[e.role];p.entry=-1;
  if(group<9&&(f<0||f==group)){
   if(sample==1)e.r=raw; // remove both
   if(sample==2){p.entry=r;e.r=raw;} // retain as input to range only
   if(sample==3)p.entry=raw; // retain as conditioning only
   if(sample>=4){
    int delta=fix3::scaleof(r)-fix3::scaleof(raw);
    e.r=code3(raw,clamp(delta*3,-48,48)); // auxiliary diagnostic
   }
  }
  int q=p.query(e,u);
  if(sample==0)ref[n]=q;
  digest=11400714819323198485ULL*digest+q;
  g[group].add(y,group==9?512:raw,group==9?512:r,ref[n],q);
  p.commit(y);
 }
 assert(k==d.nodes.size()&&j==d.a.v.size()&&frames==d.m.frames&&!p.hist.ongoing);
 for(int t=0;t<10;t++){
  out<<d.m.id<<','<<(Tiny?"Arc384":"Arc512")<<','<<f<<','<<sample<<','<<digest<<','<<t;g[t].emit(out);out<<'\n';
 }
}
int main(){
 setup();auto list=files("select");vector<string>txt(list.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int r=0;r<int(list.size());r++){
  auto&m=list[r];Data16 d(m);ostringstream out;out<<setprecision(16);vector<uint16_t>ref(d.x.n);
  for(int a=0;a<4;a++)play<false>(d,-1,a,ref,out);
  for(int a=0;a<4;a++)play<true>(d,-1,a,ref,out);
  for(int f=0;f<9;f++)play<true>(d,f,1,ref,out);
  txt[r]=out.str();cerr<<m.id<<endl;
 }
 string z="i,name,target,operation,digest,family,events,changed,origin,base,teacher,test,kl,mse\n";
 for(auto&t:txt)z+=t;
 p5::save5("path16/tables/raw.csv",z.data(),z.size());
}
