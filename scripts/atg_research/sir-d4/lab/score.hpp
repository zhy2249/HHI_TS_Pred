#pragma once
#include "field.hpp"
struct Column{int k,pen;int v[256]{};};
struct Program{
 string names;int n,rounds,fold;
 vector<vector<Column>>tab[NT];
 void read(string filename){
  ifstream f("models/"+filename+".readers");
  f>>names>>n>>rounds>>fold;assert(f&&n<=256&&rounds<=16);
  for(int t=0;t<NT;t++){
   for(char m:names){
    char mode;int task,count;f>>mode>>task>>count;assert(mode==m&&t==task);
    vector<Column>a(count);
    for(auto&e:a){
     f>>e.k>>e.pen;assert(e.k>=0&&e.k<int(field.size()));
     for(int k=0;k<n;k++){f>>e.v[k];assert(abs(e.v[k])<=24);}
     assert(f);
    }
    tab[t].push_back(move(a));
   }
  }
 }
};
struct Sum0{
 double bit=0,kl=0;
 int change=0,read=0,clip=0;
 inline void push(int y,int q,int z,int r){
  const int v=odds(q,z);
  bit+=paid(y,v);change+=v!=q;read+=r;clip+=(abs(z)>48);
  const double m=(2*q+1)/1024.;
  kl+=m*(paid(1,v)-paid(1,q))+(1-m)*(paid(0,v)-paid(0,q));
 }
};
struct Table0{
 int n[NT]{};double ref[NT]{},old[NT]{};
 vector<string> ids;
 vector<Sum0>v;
 Table0(vector<string>names):ids(names),v(NT*names.size()){}
 inline Sum0* ref0(const Record&e){
  int y=e.t>>11,a=e.task;
  n[a]++;ref[a]+=paid(y,e.r);old[a]+=paid(y,e.b);
  return v.data()+a*ids.size();
 }
 void write(ofstream&f,int id){
  int i=0;
  for(int t=0;t<NT;t++)for(auto&nm:ids){
   auto&r=v[i++];f<<id<<','<<t<<','<<nm<<','<<n[t]<<','<<ref[t]<<','<<old[t]<<','<<r.bit<<','<<r.kl<<','<<r.read<<','<<r.change<<','<<r.clip<<'\n';
  }
 }
};
void header(ofstream&f){f<<"cid,role,model,n,raw,old,cost,kl,reads,changed,clipped\n"<<setprecision(16);}

