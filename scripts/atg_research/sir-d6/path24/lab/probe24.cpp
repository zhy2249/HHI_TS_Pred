#include "law21.hpp"
#include "probe24.hpp"
using namespace try21;
struct M:probe24::Engine<16,1,true,true>{
 size_t index=0;
 const int16_t*arr=nullptr;
 int query(const Event&e,const Side&s){
  secondary=arr[index++];
  return probe24::Engine<16,1,true,true>::query(e,s);
 }
};
struct Counter{
 uint64_t n=0,change=0,prefer=0,fo=0,dir=0,diff=0,deposit=0,out=0;
};
int main(){
 setup();auto list=files("select");
 vector<pair<int,int>> plans;
 for(int i:{0,1,2,4,8,16,32,64,3,7,55,63,119})plans.push_back({0,i});
 for(int k=1;k<=7;k++)plans.push_back({k,63});
 for(int k:{1,2,3})plans.push_back({k,119});
 vector<string> output(list.size()),dist(list.size());double st=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int j=0;j<int(list.size());j++){
  auto&m=list[j];Source d(m,"select");
  ostringstream text,raw;text<<setprecision(17);
  vector<uint16_t>base(d.x.n);
  size_t idx=0;
  for(auto [mode,mask]:plans){
   M p;p.load18("path23/work/core42P.bin",".");p.arr=d.signedSum.data();p.mode=mode;p.mask=mask;
   Measure w;int fr=0;Counter c{};
   uint64_t h=d.visit(p,[&](auto&u,const Event&e,const Side&,int f,int q,int y){
    if(f!=fr){if(fr)w.flush();fr=f;}
    w.post(q,y,f==1,e.role==37);
    size_t k=p.index-1;
    if(!idx)base[k]=q;
    c.out+=q!=base[k];
    if(e.role==37)return;
    int u0=e.u,x=e.r,a=p.sub;
    auto tier=[&](int t){return min(7,len(abs(t-u0)))+8*(t<u0);};
    c.n++;c.change+=a!=x;c.prefer+=a/16!=x/16;
    c.fo+=e.role==31&&a/72!=x/72;
    c.dir+=tier(a)!=tier(x);c.deposit+=((a+4)>>3)!=((x+4)>>3);
    c.diff+=fix3::scaleof(x)!=fix3::scaleof(a);
   });
   w.flush();assert(h==w.digest&&p.index==d.x.n);
   text<<m.id<<','<<idx<<','<<mode<<','<<mask<<','<<h<<','<<w.cost<<','<<w.first<<','<<w.ep<<','<<w.total<<','<<c.n<<','<<c.change<<','<<c.prefer<<','<<c.fo<<','<<c.dir<<','<<c.deposit<<','<<c.diff<<','<<c.out<<'\n';
   idx++;
  }
  for(int q=0;q<3;q++){
   long long counts[193]{};long long uses[193]{};
   for(int i=0;i<d.x.n;i++){
    auto&e=d.x[i];if(e.role==37)continue;
    int group=e.role==31?1:(e.role>=13&&e.role<=16)?2:0;if(group!=q)continue;
    counts[abs(d.score[i])]++;uses[abs(d.score[i])]+=prior16::predict(e.u,d.score[i])!=e.u;
   }
   for(int b=0;b<193;b++)if(counts[b])raw<<m.id<<','<<q<<','<<b<<','<<counts[b]<<','<<uses[b]<<'\n';
  }
  dist[j]=raw.str();output[j]=text.str();cerr<<m.id<<" "<<omp_get_wtime()-st<<endl;
 }
 string body="i,id,mode,mask,digest,cost,first,ep,payload,n,row,band,reg,grade,deposit,diff,moved\n",raw="i,group,s,n,changed\n";
 for(auto&s:output)body+=s;for(auto&s:dist)raw+=s;
 p5::save5("path24/tables/probe.csv",body.data(),body.size());p5::save5("path24/tables/counts.csv",raw.data(),raw.size());
}
