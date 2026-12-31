// Learn an additive series of small tables. Each bit tests one causal predicate.
#define main first_stage_unused
#include "learn.cpp"
#undef main
#include <set>

constexpr int W=64;
struct Moment {
  double g=0,h=0;
  void add(const Moment&v){g+=v.g;h+=v.h;}
  double energy()const{return g*g/(h+5);}
};
using Hist=array<Moment,W>;
void grow(int g,string method,int depth,int rounds,double soft,bool clocks,ostream &report){
 const auto &z=bins85[g];
 vector<int> enabled;
 set<string> skip;
 for(auto &v:words("prior fused run alt exit entered age0 age1 gap zero gt root mis mass rank phase node runClass"))skip.insert(v);
 if(method=="J")for(auto &v:words("prev prevSide swing swing4 drift pull pull2 maxGap rate window wgt fast slow second tail slot kind head"))skip.insert(v);
 for(unsigned i=0;i<names85.size();++i){
    if(skip.count(names85[i])||names85[i]=="fullD")continue;
    if(size85[i]>1500)continue;
    if(i>=unsigned(id.at("axis")) && i<=unsigned(id.at("round")) && g!=10&&g!=12&&g!=13&&g!=16&&g!=9)continue;
    if(i>=unsigned(id.at("lastAxisX"))&&g!=10)continue;
    enabled.push_back(i);
 }
 int n=z.obs.size();
 vector<int> d(n),where(n); for(int i=0;i<n;i++)d[i]=int(z.x[id.at("fullD")][i])-48;vector<Moment> price(n);
 vector<Hist> hist(1400);
 for(int it=0;it<rounds;++it) {
   fill(where.begin(),where.end(),0);
   for(int i=0;i<n;i++){
     auto &x=z.obs[i];double b=prob(row(x.r,d[i]));
     price[i]={(1-soft)*x.label+soft*prob(x.u)-b,b*(1-b)};
   }
   vector<pair<int,int>> tests;
   for(int l=0;l<depth;++l){
     Hist total{};int len=1<<l;
     for(int i=0;i<n;i++)total[where[i]].add(price[i]);
     double best=3.0;int idx=-1,cut=-1;
     for(int j:enabled){
        auto &data=z.x[j];
        int dim=size85[j];
        // Only clear the part of each histogram used by this level.
        for(int u=0;u<dim;u++)fill_n(hist[u].begin(),len,Moment{});
        for(int i=0;i<n;i++)
           hist[data[i]][where[i]].add(price[i]);
        Hist left{};
        for(int v=0;v<dim-1;v++){
           double gain=0;
           for(int k=0;k<len;k++){
              left[k].add(hist[v][k]);const auto &L=left[k],&T=total[k];
              if(T.h<2.)continue;
              // Weighted centering within the old cell, with a complexity penalty.
              double a=L.h/T.h,m=L.g-a*T.g;
              gain+=m*m/(L.h*(1.-a)+5.);
           }
           if(gain>best+1e-6){best=gain;idx=j;cut=v;}
        }
     }
     if(idx<0)break;
     tests.emplace_back(idx,cut);
     for(int i=0;i<n;i++)where[i]|=(z.x[idx][i]>cut)<<l;
   }
   if(tests.empty())break;
   int size=1<<tests.size();
   Node cell[W]{};
   for(int i=0;i<n;++i)cell[where[i]].add(price[i].g,price[i].h,z.obs[i].domain);
   int pred[W]{};double gain=value(cell,size,pred,5.);
   if(gain<1)break;
   int nonzero=0;
   for(int k=0;k<size;k++)nonzero+=int(pred[k]!=0);
   if(!nonzero)break;
   report<<method<<' '<<g<<' '<<it<<' '<<tests.size();
   for(auto [j,cut]:tests)report<<' '<<names85[j]<<' '<<cut;
   for(int k=0;k<size;k++)report<<' '<<pred[k];
   report<<'\n';
   for(int i=0;i<n;i++)d[i]+=pred[where[i]];
 }
}
int main(int argc,char **argv){
   string root=argv[1];trainIn(root);
   vector<string> outputs(20);
   #pragma omp parallel for schedule(dynamic,1)
   for(int k=0;k<20;k++){
      ostringstream z;
      grow(k,"Z",5,8,.60,false,z);
      grow(k,"X",6,8,.43,false,z);
      grow(k,"J",5,6,.57,false,z);
      outputs[k]=z.str();
      #pragma omp critical
      cout<<names[k]<<" learned"<<endl;
   }
   ofstream out(root+"/logits.txt");
   for(auto &s:outputs)out<<s;
}
