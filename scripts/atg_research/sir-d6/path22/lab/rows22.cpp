#include "law21.hpp"
#include "driver21.hpp"
using namespace try21;
struct Eval:route21::Split{
 const int16_t*signedSum=nullptr;size_t n=0;
 inline int query(const Event&e,const Side&s){
  secondary=signedSum[n++];
  return route21::Split::query(e,s);
 }
};
int main(int argc,char**argv){
 assert(argc>1);setup();
 auto vs=files("select");string text="i,events,frames,regular,bypass,active,paths,digest,nominal,payload\n";
 for(int i=1;i<argc;i++){
  int id=stoi(argv[i]);const auto it=find_if(vs.begin(),vs.end(),[&](const Meta&v){return v.id==id;});assert(it!=vs.end());
  auto&m=*it;Source d(m,"select");Eval p;p.prepare(".");p.signedSum=d.signedSum.data();Measure w;
  vector<uint16_t>rows;rows.reserve(d.x.n);int frame=0,regular=0,bypass=0,active=0,start=0;
  auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int f,int q,int y){
   if(f!=frame){if(frame)w.flush();frame=f;}
   w.post(q,y,f==1,e.role==37);
   bool ep=e.role==37;
   if(ep)bypass++;else regular++;
   if(!p.writing){active++;start+=!p.hist.ongoing;}
   assert(q>=0&&q<=512);
   rows.push_back(uint16_t(q|(ep?1024:0)));
  });
  w.flush();assert(h==w.digest&&p.n==d.x.n&&frame==m.frames);
  ostringstream r;r<<setprecision(17)<<m.id<<','<<rows.size()<<','<<frame<<','<<regular<<','<<bypass<<','<<active<<','<<start<<','<<h<<','<<w.cost<<','<<w.total<<'\n';text+=r.str();
  p5::save5("path22/work/"+to_string(id)+".rows",rows.data(),rows.size()*2);
  cout<<id<<" "<<rows.size()<<endl;
 }
 p5::save5("path22/tables/reference.csv",text.data(),text.size());
}
