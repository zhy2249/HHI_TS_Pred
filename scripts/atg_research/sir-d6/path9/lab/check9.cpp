#include "transport9.hpp"
using namespace std;
static double loss(Learn&l,const vector<NodeEvent>&q){
 l.clear();double d=0;
 for(auto&e:q){
  Cell c;double z=prior[e.r]+l.query(e,c);
  d+=z*e.y-log1p(exp(z));l.commit(e,c);
 }
 return d;
}
int main(){
 setup();Meta m{};ifstream src("work/train.txt");assert(m.next(src));Input x(m);Extra s(m);vector<uint32_t>pos;
 node5::hintList(m,observed,pos);vector<NodeEvent>q;
 for(int j=0;j<160;j++){
  NodeEvent v{};v.source(x[j],s[j],&x[j],&s[j],j);v.where=pos[j];if(!v.pass())q.push_back(v);
  if(q.size()==96)break;
 }
 assert(q.size()==96);mt19937 rnd(1966);uniform_real_distribution<float>p(-.4f,.4f);
 for(int mode=0;mode<6;mode++){
  Learn l(mode);
  for(auto&v:l.x)for(auto&a:v.z)a=p(rnd)*.35f;
  l.train(q.data(),q.size(),0);double worst=0,power=0;
  for(int j=0;j<20;j++){
   int keys=0;double d=0;
   vector<array<float,H>>vec(l.touched.size());
   for(int v:l.touched){
    auto&x=vec[keys++];for(int k=0;k<H;k++){
     x[k]=p(rnd);d+=x[k]*l.grad[v].z[k];
    }
   }
   auto eval=[&](float rate){
    for(size_t i=0;i<vec.size();i++)for(int b=0;b<H;b++)l.x[l.touched[i]].z[b]+=rate*vec[i][b];
   };
   float eps=.002f;eval(eps);double plus=loss(l,q);eval(-2*eps);double minus=loss(l,q);eval(eps);
   double empirical=(plus-minus)/(2*eps);
   worst=max(worst,abs(empirical-d));power=max(power,abs(d));
  }
  cout<<mode<<' '<<worst<<' '<<power<<endl;
  assert(worst<.005*max(1.,power));
 }
}
