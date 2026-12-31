// Fit compact independent address bits to a more informed teacher and observed outcomes.
#include "spatial.hpp"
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
 const int level=dst.back()-'0';
 auto allow=[&](int k) {
    if(k<0||k>=74)return true;
    if(!level)return false;
    if(k<=1||k==12||k==32||k==36)return true; // centre mean and range, normalised range, reference age
    if(level==1)return false;
    if(k==2||k==3||k==5||(k>=7&&k<=18)||k==33||k==37||k==40||k==43)return true;
    if(level==2)return false;
    if(k<44)return true;
    if(level==3)return false;
    return k<=51||(k>=57&&k<=61);
 };
 for(unsigned j=0;j<482;j++){
     if(j==12||j==74||!allow(int(j)-235))continue;
     if(j<106||(group==10&&j<112)||j==148||(j>=152&&j<=155)||(j>=235&&j<260)||(j>=478)||(j>=235+32&&j<235+74))
       features.push_back(Feature{j});
 }
 vector<Data> data;
 auto samples=split(root,"fit,transfer");
 size_t total=0;
 for(auto &v:samples)total+=fs::file_size(root+"/rich/"+v.key+"/"+to_string(group)+".u16")/sizeof(Vec);
 [[maybe_unused]] const unsigned period=max(1u,unsigned((total+600000)/950000));
 unsigned serial=0;
 for(auto &v:samples){
    string suffix=v.key+"/"+to_string(group)+".u16";
    auto pf=root+"/rich/"+suffix,lf=root+"/land/"+suffix;
    if(!fs::file_size(pf))continue;
    auto x=take<Vec>(pf);auto a=take<Extra>(lf);verify(a.size()==x.size(),"features");
    struct Entry {unsigned seq,ctx;};
    auto records=take<Entry>(root+"/land2/"+v.key+"/index.u32");
    struct NodeData {uint32_t fields[8];uint16_t vec[112];};
    auto seq=take<NodeData>(root+"/land2/"+v.key+"/nodes.bin");
    unsigned cursor=0;
    for(size_t j=0;j<x.size();j++,serial++){
       while(cursor<records.size()&&Atg82::families[records[cursor].ctx]!=group)++cursor;
       verify(cursor<records.size()&&records[cursor].ctx==x[j][0],"alignment");
       unsigned z=records[cursor++].seq;
       if(!x[j][14]||!z)continue;
       verify(a[j][1]==seq[z-1].vec[1],"texture");
       
       auto reader=[&](unsigned k)->unsigned{return k<235?x[j][k]:a[j][k-235];};
       int m=x[j][2]; double p=base(m);double soft=shift(p,eval(bank[group],reader)/8192.);
       data.push_back({m,float(.65*x[j][236]+.35*soft)});
       for(auto &f:features)f.entries.push_back(f.id>=267&&f.id<309?seq[z-1].vec[f.id-235]:reader(f.id));
    }
 }
 verify(serial==total,"row count");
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
 for(unsigned it=0;it<12;it++){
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
      values[k]=clamp(int(round(51.*z.g/(z.h+10.))),-42,42);nz+=(values[k]!=0);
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
 string root=argv[1],dst=root+"/depth"+string(argv[2]);fs::create_directories(dst);
 ifstream input(root+"/ground.bin",ios::binary);
 auto size=[&](){int k=0;input.read((char*)&k,4);verify(input.good()&&k>0&&k<1000,"trees");return k;};
 for(auto &g:bank){g.resize(size());for(auto&t:g){t.resize(size());input.read((char*)t.data(),t.size()*8);verify(input.good(),"load");}}
 vector<int> order={0,2,1,3,4,6,9,10,7,14,15,16,18,19,8,5,11,17};
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<int(order.size());i++)study(root,dst,order[i]);
}
