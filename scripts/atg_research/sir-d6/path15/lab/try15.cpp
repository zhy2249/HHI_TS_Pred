#include "prism13.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;using namespace positions12;using namespace edge7;
struct Data15{
 Meta m;Input x;Extra s;Prepared a;vector<Spot>nodes;
 Data15(const Meta&l):m(l),x(l),s(l),nodes(node5::readnode(node5::nnfile(m.id))){
  ostringstream path;path<<"path4/work/signs/"<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";a.load12(path.str(),x,s);
 }
};
template<bool Hist>void run(const Data15&d,string name,ostream&out){
 prism13::Engine<Hist> a;a.prepare(".");
 if(name!="orig"){
  if(name.size()>2&&name[1]=='-'){
   PackedWeights<false,false> b;b.read9("path15/work/"+name.substr(2)+".dat",0);
   if(name[0]=='W')memcpy(a.net.stateCode,b.stateCode,sizeof b.stateCode);
   else if(name[0]=='R'){
    memcpy(a.net.terms+1536*16,b.terms+1536*16,1424*16);
    memcpy(a.net.exp+768,b.exp+768,712);
   }else abort();
  }else a.net.read9("path15/work/"+name+".dat",0);
 }
 size_t j=0,k=0;int frames=0;double bits=0,ep=0,initial=0;uint64_t hash=0;
 for(size_t i=0;i<d.x.n;i++){
  auto e=d.x[i];auto&s=d.s[i];int y=e.y;e.y^=1;
  if(s.flag&32){a.reset();frames++;}
  if(k<d.nodes.size()&&d.nodes[k].at==i)a.begin(d.nodes[k++]);
  if(e.role==37&&(s.line==4160||s.line==4648))d.a.v.at(j++).feed(a);
  auto q=a.query(e,s);a.commit(y);
  hash=11400714819323198485ULL*hash+q;
  double b=price[q][y];bits+=b;if(e.role==37)ep+=b;if(frames==1)initial+=b;
 }
 assert(j==d.a.v.size()&&k==d.nodes.size()&&frames==d.m.frames&&!a.hist.ongoing);
 out<<d.m.id<<','<<(Hist?"PrismH":"PrismS")<<','<<name<<','<<d.x.n<<','<<bits<<','<<ep<<','<<initial<<','<<hash<<'\n';
}
int main(int argc,char**argv){
 assert(argc>=3);setup();auto a=files("select");vector<string>ans(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];Data15 d(m);ostringstream out;out<<setprecision(16);
  for(int t=2;t<argc;t++){string key=argv[t];if(key[0]=='+')run<true>(d,key.substr(1),out);else run<false>(d,key,out);}
  ans[j]=out.str();cerr<<j<<' '<<m.id<<endl;
 }
 string header="i,parent,mode,n,bits,ep,first,digest\n";for(auto&s:ans)header+=s;
 p5::save5("path15/tables/"+string(argv[1])+".csv",header.data(),header.size());
}
