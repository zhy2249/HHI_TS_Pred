#include "robust10.hpp"
using namespace std;
static double loss(Learn&l,const vector<NodeEvent>&q,vector<float>&active){
 l.clear();double d=0;
 for(auto&e:q){
  Cell c;double z=prior[e.r]+l.query(e,c);
  for(float w:c.act.z)active.push_back(w);
  d+=z*e.y-log1p(exp(z));l.commit(e,c);if(e.stop(l.variant))active.push_back(c.der);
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
 for(int mode=0;mode<8;mode++){
  Learn l(mode);
  for(auto&v:l.x)for(auto&a:v.z)a=p(rnd)*.35f;
  l.train(q.data(),q.size(),0);double worst=0,power=0;
  vector<float>base;loss(l,q,base);int halves=0;auto seed=l.x;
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
   double empirical=0;float eps=.002f;
   while(true){
    vector<float>plus,minus;
    l.x=seed;eval(eps);double before=loss(l,q,plus);
    l.x=seed;eval(-eps);double after=loss(l,q,minus);l.x=seed;
    if(plus==base&&base==minus){empirical=(before-after)/(2*eps);break;}
    ++halves;eps*=.5f;assert(eps>1e-7f);
   }
   worst=max(worst,abs(empirical-d));power=max(power,abs(d));
  }
  cout<<mode<<' '<<worst<<' '<<power<<' '<<halves<<endl;
  assert(worst<.005*max(1.,power));
 }
}
