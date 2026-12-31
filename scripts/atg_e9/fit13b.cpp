#include "scale3.hpp"
// Fit compact independent address bits to a more informed teacher and observed outcomes.
#include "spatial.hpp"
#include "hazard13.hpp"
#include <random>
struct Split{uint16_t key;uint8_t left,right;uint16_t cut;int16_t value;};
using Tree=vector<Split>;
static vector<Tree> bank[NUM];
using Vec=array<uint16_t,237>;
using Extra=array<uint16_t,247>;
static double base(unsigned q){return (q+.5)/512.;}
static double shift(double a,double u){return a/(a+(1.-a)*exp(-u));}
template<class F>inline int eval(const vector<Tree>&b,F x){
 int s=0;
 for(auto &t:b){
  auto p=&t[0];while(p->key!=65535)p=&t[x(p->key)<=p->cut?p->left:p->right];
  s+=p->value;
 }
 return s;
}
struct Data{int m;float target;int s=0;};
struct Feature{unsigned id;vector<uint16_t> entries;vector<unsigned> cuts;vector<uint8_t> bins;};
struct Pair{float g=0,h=0;inline void add(const Pair&b){g+=b.g;h+=b.h;}};
struct Node{float g=0,h=0;int n=0;};
constexpr unsigned W=64;
inline double sq(double x){return x*x;}
static void study(const string &root,const string&dst,int group){
 const auto tag=dst+"/"+to_string(group)+".fit";
 if(fs::exists(tag)&&fs::file_size(tag)>0){cout<<"reuse "<<group<<endl;return;}
 vector<Feature> features;
 const int level=dst.back()-'A';
 for(unsigned id=0;id<182;id++){
     if(id>=80&&id<116)continue;
     if(!level&&((id>=140&&id<155)||id==159||id==163||id==168||id==169))continue;
     features.push_back(Feature{id});
 }
 vector<Data> data;
 auto samples=split(root,"fit,transfer");
 size_t total=0;
 for(auto&v:samples)total+=fs::file_size(root+"/rich/"+v.key+"/"+to_string(group)+".u16")/sizeof(Vec);
 data.reserve(total);
 for(auto &f:features)f.entries.reserve(total);
 for(auto &v:samples){
    string pf=root+"/rich/"+v.key+"/"+to_string(group)+".u16";
    if(!fs::file_size(pf))continue;
    auto a=take<Vec>(pf);
    for(auto &x:a){
       if(!x[60]||x[60]>x[65]||!x[124]||!x[125]||x[121]<x[122]||x[236]>1)throw std::runtime_error("causality invariant");
       unsigned q=(group==12&&x[14])?x[1]:x[2];
       if(level>=2&&unsigned(level-2)!=x[14])continue;
       Aligned13 z;z.measure(x.data(),group,q);
       data.push_back({int(q),float(x[236])});
       for(auto&f:features)f.entries.push_back(z.u[f.id]);
    }
 }
 verify(data.size()<=total&&data.size()>0,"feature alignment");
 unsigned n=data.size();if(!n){ofstream a(tag);return;}
 for(auto &f:features){
   vector<unsigned> counts(65536);
   for(auto u:f.entries)counts[u]++;
   vector<uint8_t> placement(65536);unsigned rem=0,done=0;
   for(unsigned j=0;j<counts.size();j++){
      placement[j]=f.cuts.size();rem+=counts[j];done+=counts[j];
      if(rem>n/48&&n-done>n/256){f.cuts.push_back(j);rem=0;}
   }
   f.bins.reserve(n);
   for(auto x:f.entries)f.bins.push_back(placement[x]);
   vector<uint16_t>().swap(f.entries);
 }
 vector<unsigned char> cell(n);
 vector<Pair> gradients(n);
 vector<array<Pair,W>> hist(50);
 ostringstream report;
 for(unsigned it=0;it<6;it++){
    for(unsigned j=0;j<n;j++){
       Data &x=data[j];double p=shift(base(x.m),x.s/64.);
       gradients[j]={float(x.target-p),float(p*(1-p))};
    }
    fill(cell.begin(),cell.end(),0);
    vector<pair<unsigned,unsigned>> selected;
    for(unsigned bit=0;bit<6;bit++){
       unsigned width=1<<bit;array<Pair,W> all{};
       for(unsigned j=0;j<n;j++)all[cell[j]].add(gradients[j]);
       double best=3.6;int id=-1,threshold=-1;
       for(unsigned k=0;k<features.size();k++){
           const auto &f=features[k];if(f.cuts.empty())continue;
           for(unsigned j=0;j<=f.cuts.size();j++)fill_n(hist[j].begin(),width,Pair{});
           for(unsigned j=0;j<n;j++)hist[f.bins[j]][cell[j]].add(gradients[j]);
           array<Pair,W> l{};
           for(unsigned t=0;t<f.cuts.size();t++){
             double gain=0;
             for(unsigned j=0;j<width;j++){
                 l[j].add(hist[t][j]);auto a=all[j];
                 if(a.h<=2)continue;
                 double ratio=clamp(double(l[j].h)/a.h,0.,1.);
                 gain+=sq(l[j].g-ratio*a.g)/(l[j].h*(1.-ratio)+8.);
             }
             if(gain>best){best=gain;id=k;threshold=t;}
           }
       }
       if(id<0)break;
       const auto &f=features[id];
       for(unsigned j=0;j<n;j++)cell[j]|=(f.bins[j]>threshold)<<bit;
       selected.emplace_back(f.id,f.cuts[threshold]);
    }
    if(selected.empty())break;
    Node nodes[W]{};
    for(unsigned i=0;i<n;i++){auto &h=nodes[cell[i]];h.g+=gradients[i].g;h.h+=gradients[i].h;++h.n;}
    int values[W]{};unsigned length=1u<<selected.size();int nz=0;
    for(unsigned k=0;k<length;k++){
      const auto &z=nodes[k];
      values[k]=clamp(int(round(38.*z.g/(z.h+24.))),-42,42);nz+=(values[k]!=0);
    }
    if(!nz)break;
    report<<group<<' '<<it<<' '<<selected.size();
    for(auto [id,cut]:selected)report<<' '<<id<<' '<<cut;
    for(unsigned i=0;i<length;i++)report<<' '<<values[i];
    report<<'\n';
    for(unsigned j=0;j<n;j++)data[j].s+=values[cell[j]];
 }
 auto text=report.str();
 ofstream tmp(tag+".part");tmp<<text;tmp.close();fs::rename(tag+".part",tag);
 #pragma omp critical
 cout<<group<<" "<<names[group]<<" "<<n<<" entries, "<<count(text.begin(),text.end(),'\n')<<" terms"<<endl;
}
int main(int argc,char**argv){
 string root=argv[1];
 for(char key:std::string("ABCD")){
   string dst=root+"/halo13"+key;fs::create_directories(dst);
   #pragma omp parallel for schedule(static)
   for(int g=12;g<=13;g++)study(root,dst,g);
   cout<<"regime "<<key<<" complete"<<endl;
 }
}
