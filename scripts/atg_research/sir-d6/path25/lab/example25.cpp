#include "schedule25.hpp"
#include "model25.hpp"
using namespace span25;
namespace exact25 {
using Main=survivor::Path<56,8>;
using Vec=std::array<int16_t,8>;
static Vec lanes(__m128i v){Vec x;memcpy(x.data(),&v,16);return x;}
template<class V>string list(const V&v){ostringstream a;int i=0;for(auto z:v){if(i++)a<<' ';a<<int(z);}return a.str();}
struct Inspect:Main{
 const int16_t *ptr;int pos=0;int first=0,steps=0,a=0,b=0,d=0,E=0;
 Vec w{},old{};survivor::Coordinates c;
 ostringstream buf;string picked;
 void reset(){
  Main::reset();assert(lanes(state25)==Vec{}&&err==0);E=0;
 }
 int query(const Event&e,const Side&s){
  if(e.role>=14&&e.role<=16)amount=first;else secondary=ptr[pos];
  ++pos;
  if(e.role==13){
   bool imp=!hist.ongoing;int q=Main::query(e,s);
   c.fix<56>(*this,e.u,q,s,imp);first=amount;return q;
  }
  int q=Main::query(e,s);
  if(e.role>=14&&e.role<=16){
   if(hist.part==2){
    steps++;int sum[2]{};E=0;
    for(int t=0;t<2;t++)for(int j=0;j<56;j++)sum[t]+=weight[t][j]*int(c.z[j]);
    int dot=0;old=lanes(state25);
    for(int j=0;j<8;j++){
     w[j]=(gain[j]*int(c.z[idx[j]])+8)>>4;dot+=w[j]*old[j];
    }
    assert(lanes(move25)==w);
    a=(sum[0]+32)>>6;b=(sum[1]+32)>>6;d=clamp((dot+128)>>8,-4096,4096);
    buf.str("");buf.clear();
   }
   assert(level==a+(hist.part-2)*b+d&&step==b&&old==lanes(state25));
  }
  return q;
 }
 void commit(int y){
  if(t<14||t>16){Main::commit(y);return;}
  int k=hist.part;auto h=old,r=lanes(decay);
  int l=fix3::scaleof(raw),f=clamp(level+l*slope,-24576,24576);
  E+=1024*y-2*record-1;
  if(!y||k==7)for(int j=0;j<8;j++){
   int z=clamp((w[j]*E+128)>>8,-32768,32767);
   h[j]=clamp(((r[j]*old[j]+16384)>>15)+z,-32768,32767);
  }
  if(picked.empty())buf<<(pos-1)<<','<<k<<','<<a<<','<<b<<','<<d<<','<<raw<<','<<l<<','<<f<<','<<((f+128)>>8)<<','<<row<<','<<record<<','<<y<<','<<E<<','<<list(w)<<','<<list(old)<<','<<list(h)<<','<<list(c.z)<<'\n';
  if(picked.empty()&&k==5&&!y&&abs(d)>12)picked=buf.str();
  Main::commit(y);assert(lanes(state25)==h&&E==err);
 }
};
void audit(){
 auto ls=files("select");auto it=find_if(ls.begin(),ls.end(),[](auto&k){return k.id==30;});assert(it!=ls.end());
 Source s(*it,"select");Inspect x;x.ptr=s.signedSum.data();x.load25("path25/work/Path25.bin",".",18366336477671395693ULL);
 auto hash=s.visit(x,[](auto&,const auto&,const auto&,int,int,int){});
 assert(hash==6115930348675900012ULL&&!x.picked.empty()&&x.steps==21773);
 store25("example","index,k,A,B,delta,raw,L,score,round,row,final,y,E,w,old,new,z\n"+x.picked);
 ostringstream v;v<<"label,object,parent,delta\n";
 auto rec=[&](const char*name,size_t n){v<<name<<','<<n<<','<<sizeof(Teacher)<<','<<n-sizeof(Teacher)<<'\n';};
 rec("Keep25",sizeof(survivor::Path<0,0>));rec("Entry25",sizeof(survivor::Path<16,0>));rec("Side25",sizeof(survivor::Path<32,8>));rec("Path25",sizeof(Main));
 store25("layout",v.str());
 int fails=0;
 for(auto item:{"Keep25","Side25","Path25","Entry25"})try{
   Main q;q.load25(string("path25/work/")+item+".bin",".",18366336477671395692ULL);
  }catch(const runtime_error&){fails++;}
 assert(fails==4);
 cout<<hash<<" scalar endpoints "<<x.steps<<" wrong identities "<<fails<<endl;
}
}
int main(){setup();exact25::audit();}
