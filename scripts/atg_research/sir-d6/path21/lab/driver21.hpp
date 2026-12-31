#pragma once
#include "driver18.hpp"
#include "model21.hpp"
#include "tune21.hpp"
namespace route21{
template<int Form,bool Cheap>struct Variant:joint21::Engine<Form,1>{
 void prepare(const string&root){
  this->load18(root+"/path21/work/"+(Form?"ctrl9.data":"ctrl1.data"),root);
 }
};
using Sum=Variant<0,false>;
using Split=Variant<2,false>;
using Thin=Variant<0,true>;
using Share=Variant<2,true>;
struct Tape:route18::Tape{
 update21::Split21 signs;
 void load(const string&root,const Meta&m,const Input&x,const string&path){
  run16::Tape::load(root,m,x,path);
  ifstream f(root+"/path21/work/Reduced21.data",ios::binary);f.read((char*)model[1],sizeof model[1]);assert(f&&f.peek()==EOF);
  ifstream k(root+"/path21/work/signs.data",ios::binary);k.read((char*)signs.mask,sizeof signs.mask);assert(k&&k.peek()==EOF);
 }
 template<int Form,bool Lite>inline int predict(Variant<Form,Lite>&p,Event e,const Side&s,size_t n)const{
  if(e.role!=37){
   int g=st2::family[e.c],sub=prior16::task(g,e.role),left=0,right=0;
   auto*a=(prior16::obtain[g]?data->extra:data->kept).v.data()+offset[n];
   for(int i=0;i<prior16::width[g];i++){
    if(a[i]==255)continue;
    int j=t.start[g]+i;
    int v=t.rows[j].bias+t.rows[j].m[sub]*model[Lite][j][a[i]];
    if(Form&&signs.mask[g][i]<0)right+=v;else left+=v;
   }
   p.amount=clamp(left+right,-192,192);
   p.secondary=clamp(left-right,-192,192);
   e.r=prior16::predict(e.u,p.amount);
  }
  return p.query(e,s);
 }
 using route18::Tape::predict;
};
}
