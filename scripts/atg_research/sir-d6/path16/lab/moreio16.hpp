#pragma once
#include "extended16.hpp"
#include "positions12.hpp"
#include "view9.hpp"
#include "prior16.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
namespace joint16{
using prior16::obtain;using prior16::Keys;using prior16::Teacher;using prior16::task;using prior16::width;
constexpr double invUnit=64./M_LN2;
inline string number(int id){string s=to_string(id);return string(3-s.size(),'0')+s;}
struct Batch{
 const Meta&m;Input x;Extra s;Prepared z;vector<Spot>nodes;
 string part,path,root;
 Batch(const Meta&l,const string&section,const string&home="."):m(l),x(l),s(l),part(section),root(home){
  string id=number(m.id);string repo=section=="ctc"?"ctc/"+id+"/node":"nodes/"+id;
  nodes=node5::readnode(root+"/path5/work/"+repo+"/node.data");
  string prior=section=="ctc"?"/path12/work/ctcsigns/":section=="check"?"/path12/work/signs/":"/path4/work/signs/";
  z.load12(root+prior+id+"/phase.bin",x,s);
  path=root+"/path16/work/"+(section=="ctc"?"ctckeys/":"keys/")+id;
 }
 template<class E,class Before,class After>uint64_t visit(E&p,Before input,After result)const{
  Keys data(m.file,path);
  size_t j=0,k=0;int frames=0;uint64_t h=0;
  for(size_t i=0;i<x.n;i++){
   auto e=x[i];auto&u=s[i];int y=e.y;e.y^=1;
   if(u.flag&32){assert(j==z.count.at(frames));p.reset();frames++;}
   if(k<nodes.size()&&nodes[k].at==i)p.begin(nodes[k++]);
   int g=20,t=0;const U*a=nullptr;int old=e.r;
   if(e.role!=37){
    g=st2::family[e.c];t=task(g,e.role);a=data.next(g);input(e,g,t,a);
   }else if(u.line==4160||u.line==4648)z.v.at(j++).feed(p);
   int q=p.query(e,u);
   result(g,t,a,y,q,old,e,p);h=h*11400714819323198485ULL+q;
   p.commit(y);
  }
  assert(k==nodes.size()&&j==z.v.size()&&frames==m.frames&&data.end());
  return h;
 }
};
inline void save(const string&name,const string&buf){
 p5::save5("path16/tables/"+name+".csv",buf.data(),buf.size());
}
}
