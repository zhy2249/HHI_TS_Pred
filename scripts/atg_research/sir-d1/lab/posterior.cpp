#include "observations.hpp"
// Logarithmic loss of a family of causal probability mixtures. Real-valued reference only.
using Values=array<double,4>;
constexpr double prior[4]={.5,.25,.125,.125};
double mix(const Values&x){
 double mx=*max_element(x.begin(),x.end()),s=0;
 for(int i=0;i<4;i++)s+=prior[i]*exp2(x[i]-mx);
 return mx+log2(s);
}
void sum(Values&u,const Values&v){for(int j=0;j<4;j++)u[j]+=v[j];}
double join(double a,double b){return max(a,b)+log2(1+exp2(-abs(a-b)))-1;}
int main(){
 init();
 array<int,37> unit={0,0,0,0,2,2,2,5,5,5,3,3,3,4,4,4,4,1,1,1,6,6,6,6,7,7,7,7,6,8,8,8,7,8,8,7,6};
 ifstream list("work/list.txt");Case k;int count=0;
 ofstream out("tables/posterior.csv");out<<setprecision(14)<<"case,t,quarter,half,one,fixed_two,one_state,two_state,nine,private37,tree,best_one,best_nine,best_private,merge_all,prior_cost,joint_score\n";
 while(k.read(list)){
  int frame=-1;array<Values,37>g{};
  auto done=[&](){
    if(frame<0)return;
    Values all{},neutral{},active{};array<Values,9> nine{};
    double m37=0,m9=0,best37=0,best9=0,soft=0;double each[9]={};int arity[9]={};
    for(int i=0;i<37;i++){
     sum(all,g[i]);sum(nine[unit[i]],g[i]);sum(i==31?neutral:active,g[i]);
     double s=mix(g[i]);each[unit[i]]+=s;arity[unit[i]]++;
     m37+=s;best37+=*max_element(g[i].begin(),g[i].end());
    }
    for(int i=0;i<9;i++){
     auto&v=nine[i];double joint=mix(v);m9+=joint;soft+=join(joint,each[i]);best9+=*max_element(v.begin(),v.end());
    }
    double m1=mix(all),m2=mix(active)+mix(neutral),tree=join(m1,soft);
    assert(m1>=-1.0000001&&m2>=-2.000001&&m9>=-9.000001&&m37>=-37.0000001&&tree>=-2.000001);
    assert(m1+3.0000001>=*max_element(all.begin(),all.end())&&m9+27.000001>=best9&&m37+111.0000001>=best37);
    out<<k.name<<','<<frame<<','<<all[1]<<','<<all[2]<<','<<all[3]<<','<<active[1]+neutral[3]<<','<<m1<<','<<m2<<','<<m9<<','<<m37<<','<<tree<<','<<*max_element(all.begin(),all.end())<<','<<best9<<','<<best37<<','<<m1-m37<<','<<best37-m37<<','<<soft<<'\n';
  };
  visit(k,[&](const Event&e){
   if(!e.position){done();frame++;g={};}
   int r=e.row[1];double before=paid(e.y,r);
   if(e.delta)for(int i=1;i<=3;i++)g[e.part][i]+=before-paid(e.y,odds(r,cut(e.delta,1<<(3-i))));
  });
  done();assert(frame+1==k.frames);count++;
 }
 assert(count==64);
}
