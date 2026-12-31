#pragma once
#include "base17.hpp"
#include "input16.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
namespace studio17{
inline string pad(int i){string q=to_string(i);return string(3-q.size(),'0')+q;}
struct Study{
 const Meta&m;Input x;Extra s;Prepared a;vector<Spot>nodes;vector<int16_t>score;
 Study(const Meta&item,const string&part):m(item),x(m),s(m),nodes(node5::readnode(node5::nnfile(m.id))),score(x.n){
  assert(part=="select"||part=="train");
  const string id=pad(m.id);
  a.load12("path4/work/signs/"+id+"/phase.bin",x,s);
  run16::Tape t;t.load(".",m,x,"path16/work/keys/"+id);
  for(size_t j=0;j<x.n;j++)if(x[j].role!=37)score[j]=t.score(0,j,st2::family[x[j].c],x[j].role);
 }
 template<class P,class Fn>uint64_t visit(P&p,Fn fun)const{
  size_t j=0,k=0;int frames=0;uint64_t dig=0;
  for(size_t i=0;i<x.n;i++){
   auto e=x[i];int y=e.y;e.y^=1;auto&u=s[i];
   if(u.flag&32){assert(a.count.at(frames)==j);frames++;p.reset();}
   if(k<nodes.size()&&nodes[k].at==i)p.begin(nodes[k++]);
   if(e.role==37&&(u.line==4160||u.line==4648))a.v.at(j++).feed(p);
   p.amount=score[i];if(e.role!=37)e.r=prior16::predict(e.u,p.amount);
   int q=p.query(e,u);assert(q>=0&&q<=512);
   dig=dig*11400714819323198485ULL+q;
   fun(p,e,u,frames,q,y);
   p.commit(y);
  }
  assert(k==nodes.size()&&j==a.v.size()&&!p.hist.ongoing&&frames==m.frames);
  return dig;
 }
};
inline void save17(const string&name,const string&txt){p5::save5("path17/tables/"+name+".csv",txt.data(),txt.size());}
}
