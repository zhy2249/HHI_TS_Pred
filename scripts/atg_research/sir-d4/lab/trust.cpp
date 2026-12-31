#include "score.hpp"
struct Trust{
 double g=0,h=0;
 int a=-1,scale=0;
 int get(int lag=0){
  double f=g/(h+2.5);return clamp(int(lround(f*16)),0,24);
 }
 void advance(double delta,int q,int y){
  double p=(q+.5)/512;
  g+=delta*(y-p);h+=delta*delta*p*(1-p);
 }
};
int adj(int d,int m){int x=d*m;return (abs(x)+8)/16*(x<0?-1:1);}
struct State0{
 Trust top,group[9],sub[NT],block[NT];
 int fr=-1;
};
int main(int argc,char**argv){
 setup();int nf=define();
 string ver=argv[1];
 ofstream f("tables/"+ver+"_trust.csv");header(f);
 for(auto&s:segments)if(s.title<4){
  Program m;m.read(argv[2]+to_string(s.title));assert(m.fold==s.title);
  vector<string>tags;vector<int>solutions;
  for(int i=0;i<int(m.names.size());i++){
   const char c=m.names[i];if(string("IMJ").find(c)==string::npos)continue;
   solutions.push_back(i);
   for(string a:{"A4","A8","A12","A16","G","N","T","B"})tags.push_back(string(1,c)+a);
  }
  vector<State0> states(solutions.size());Table0 acc(tags);
  stream(s,[&](const Record&e,const Bus&b){
   int y=e.t>>11,q=e.b,t=e.task,g=dir0[t];
   auto*a=acc.ref0(e);U key[NF];build(e,b,key);
   for(int ii=0;ii<(int)solutions.size();ii++){
    int j=solutions[ii];const auto&v=m.tab[t][j];int d=0;
    for(auto&z:v)d+=z.v[key[z.k]&(m.n-1)];
    State0&r=states[ii];if(e.fr!=r.fr){r=State0();r.fr=e.fr;}
    for(int k:{4,8,12,16})(a++)->push(y,q,adj(d,k),v.size());
    for(auto*z:{&r.top,&r.group[g],&r.sub[t],&r.block[t]}){
     (a++)->push(y,q,adj(d,z->get()),v.size());
     z->advance(eta*d,q,y);
    }
    if(r.block[t].h>18){r.block[t].g*=.5;r.block[t].h*=.5;}
   }
  });acc.write(f,s.i);
 }
}
