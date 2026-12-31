#include "law21.hpp"
#include "driver21.hpp"
#include "reuse22.hpp"
#include "fuse22.hpp"
using namespace try21;
using Reuse=life22::Engine<2,1>;
using Fuse=fuse22::Engine<2,1>;
struct Bundle{
 route21::Split base;
 Reuse first;
 Fuse second;
 const Source& d;
 int amount=0;
 size_t n=0;
 uint64_t flips=0;
 Bundle(const Source& rec):d(rec){
  base.prepare(".");first.load18("path21/work/ctrl9.data",".");second.load18("path21/work/ctrl9.data",".");
 }
 void reset(){base.reset();first.reset();second.reset();}
 void begin(const Spot&q){base.begin(q);first.begin(q);second.begin(q);}
 void selectSlot(int x,int y,int mag,int type,bool start){
  base.selectSlot(x,y,mag,type,start);first.selectSlot(x,y,mag,type,start);second.selectSlot(x,y,mag,type,start);
 }
 decltype(base.hist)&hist=base.hist;
 template<class P>void inspect(const P&ref)const{
  assert(ref.record==base.record&&base.stage==ref.stage&&ref.row==base.row&&ref.writing==base.writing);
  assert(ref.word.id==base.word.id&&ref.hist.ongoing==base.hist.ongoing);
  if(base.writing)return;
  assert(!memcmp(ref.word.key,base.word.key,12));
  assert(!memcmp(&ref.feed,&base.feed,32)&&!memcmp(&ref.ss,&base.ss,32));
  assert(!memcmp(&ref.adapt.features,&base.adapt.features,32));
 }
 int query(Event e,const Side&s){
  base.amount=first.amount=second.amount=amount;
  base.secondary=first.secondary=second.secondary=d.signedSum[n++];
  int r=base.query(e,s);e.y^=1;
  int a=first.query(e,s);
  if(which(e)>=0||e.role==37){
   auto &u=e.extra;u.sp=u.occupied=u.fr=u.route=u.legal=u.shape=63;flips++;
  }
  if(e.role!=37){e.run=e.already=e.prefix=255;}
  int b=second.query(e,s);assert(r==a&&a==b);inspect(first);inspect(second);
  return r;
 }
 void commit(int y){
  first.commit(y);base.commit(y);second.commit(y);
  assert(!memcmp(&base.state,&first.state,sizeof base.state)&&!memcmp(&base.state,&second.state,sizeof base.state));
 }
};
int main(){
 setup();
 ostringstream out;
 out<<"i,cfg,frames,events,flipped,digest,baseBytes,reuseBytes,fuseBytes\n";
 for(const auto&m:files("select")){
  Source d(m,"select");Bundle all(d);
  auto h=d.visit(all,[](auto&,const Event&,const Side&,int,int,int){});
  assert(all.n==d.x.n);
  out<<m.id<<','<<m.cfg<<','<<m.frames<<','<<all.n<<','<<all.flips<<','<<h<<','<<sizeof all.base<<','<<sizeof all.first<<','<<sizeof all.second<<'\n';
  cout<<m.id<<' '<<all.n<<' '<<h<<endl;
 }
 auto s=out.str();p5::save5("path22/tables/exact.csv",s.data(),s.size());
}
