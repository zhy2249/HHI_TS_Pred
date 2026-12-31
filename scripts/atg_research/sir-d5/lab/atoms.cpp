#include "signals.hpp"
struct Gen{
 ofstream f; Prefix p;
 int seq=0;int n=0;int num=0;int regular=0;Token last{};
 void reset(int j){p=Prefix{};seq=j;last={};}
 void finish(){}
 void emit(Token&t){
  t.earlier=p.task;t.prior=p.prev;t.run=min(255,p.run);t.ones=min(255,p.ones);t.last=p.y;t.word=p.word;
  t.tail=min(255,p.prevN);t.prefix=p.pre&255;t.already=min(p.count,255);t.history=p.ep8;t.index1=min(255,p.group);t.seq=seq;
  f.write((char*)&t,sizeof t);n++;
 }
 void reg(const Regular&r){
  const auto&e=r.event;
  Token t{uint16_t(e.t&2047),e.r,e.b,r.row,U(e.t>>11),e.task,e.phase,e.plane,e.lw,e.lh,e.depth,e.mode,e.skip,e.merge};
  emit(t);p.inc(r);last=t;regular++;
 }
 void ep(int v,int,int){
  Token t=last;t.c=1362;t.u=t.r=t.w=256;t.role=37;t.y=v;emit(t);p.bit(v);num++;
 }
};
int main(){
 start5();
 ofstream out("tables/counts.csv");out<<"cid,events,ep,regular\n";
 for(auto&s:panel){
  Gen g;g.f.open("work/"+s.key+".tok",ios::binary);
  process(s,g);assert(g.regular==s.n&&g.num+g.regular==g.n&&g.f);
  out<<s.id<<','<<g.n<<','<<g.num<<','<<g.regular<<'\n';
 }
}
