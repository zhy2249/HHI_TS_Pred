#include "law21.hpp"
#include "driver21.hpp"
using namespace try21;
struct Observer:route21::Split{
 const int16_t*signs;size_t j=0;
 inline int query(const Event&e,const Side&s){secondary=signs[j++];return route21::Split::query(e,s);}
};
struct Stats{
 uint64_t n=0,prefix=0,full=0,attr=0,agree=0,groups=0,nodes=0,pow2=0,repeat=0;
};
int main(){
 setup();auto entries=files("select");
 std::ostringstream out;out<<"i,cfg,category,events,repeat,starts,same5,same11,sameDir,live4,newnode,pow2,units,first5,digest\n";
 for(auto&m:entries){
  Source d(m,"select");Observer a;a.prepare(".");a.signs=d.signedSum.data();Stats stats[5];
  int prevframe=-1,age=0;
  uint64_t key=~0ULL;Atom prev{};int rev=-2;size_t node=0;
  auto h=d.visit(a,[&](auto&u,const Event&e,const Side&s,int f,int q,int y){
   if(f!=prevframe){key=~0ULL;rev=-2;prevframe=f;age=0;}
   if(node<d.nodes.size()&&d.nodes[node].at==u.j-1){node++;age=0;}
   int cat=u.writing?4:u.word.kind==1?(e.role==31?1:2):u.word.kind==0?0:3;
   auto&x=stats[cat];x.n++;if(u.writing)return;
   const auto&v=u.word;
   if(u.hist.ongoing){x.repeat++;return;}
   if(!age++)x.nodes++;
   uint64_t k=0;memcpy(&k,v.key,5);
   bool same=k==key;
   if(same)x.prefix++;
   if(same&&v.kind==prev.kind&&memcmp(v.key+6,prev.key+6,5)==0)x.full++;
   if(rev==int(v.group*512+v.band*16+v.grade))x.agree++;
   if(same&&age>4)x.attr++;
   if(v.kind==1){int w=s.val[0],ht=s.val[1];x.pow2+=w>0&&ht>0&&!(w&(w-1))&&!(ht&(ht-1));}
   rev=int(v.group*512+v.band*16+v.grade);key=k;prev=v;
  });
  assert(node==d.nodes.size()&&a.j==d.x.n);
  for(int i=0;i<5;i++){
   const auto&x=stats[i];auto q=i==4?0:x.n-x.repeat;
   out<<m.id<<','<<m.cfg<<','<<i<<','<<x.n<<','<<x.repeat<<','<<q<<','<<x.prefix<<','<<x.full<<','<<x.agree<<','<<x.attr<<','<<x.nodes<<','<<x.pow2<<','<<q*12+x.repeat*2<<','<<x.prefix*5<<','<<h<<'\n';
  }
  cout<<m.id<<" "<<h<<endl;
 }
 string text=out.str();p5::save5("path22/tables/life.csv",text.data(),text.size());
}
