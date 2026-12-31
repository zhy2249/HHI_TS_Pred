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

struct Gate14{
 int k=0;int f[6]{},t[6]{},v[64]{};
 int output(const Aligned13 &x)const{
   int slot=0;for(int j=0;j<k;j++)slot|=int(x.u[f[j]]>t[j])<<j;
   return v[slot];
 }
};
struct Teacher14{
 vector<Gate14> f[3];
 Teacher14(const string&root,int g,int inter){
    for(int i=0;i<3;i++){
       int id=i==2?i+inter:i;
       ifstream file(root+"/halo13"+char('A'+id)+"/"+to_string(g)+".fit");
       int a,n;Gate14 z;
       while(file>>a>>n>>z.k){
           verify(a==g&&n==f[i].size()&&z.k<=6,"bad teacher");
           for(int j=0;j<z.k;j++)file>>z.f[j]>>z.t[j];
           for(int j=0;j<(1<<z.k);j++)file>>z.v[j];
           verify(bool(file),"bad teacher values");f[i].push_back(z);
       }
       verify(f[i].size()==6,"teacher incomplete");
    }
 }
 int apply(unsigned q,const Aligned13 &x)const{
    int sum=0;
    for(int j=0;j<3;j++)for(auto &b:f[j])sum+=(j==2?2:1)*b.output(x);
    sum/=4;
    return row(q,(23*sum+(sum<0?-32:32))/64);
 }
};
static inline int hist14(const uint16_t*x){
 uint64_t h=0;
 for(int j=155;j>=152;j--)h=(h<<16)|x[j];
 return AtgE4::delta(x[0],h,4);
}
struct Data{int m;float target;int s;};
struct Aggregate14 {double total=0,one=0;};
struct Prices14{
 double a[512],b[512];
 Prices14(){
    for(int j=0;j<512;j++){
        a[j]=-log1p(-base(j));
        b[j]=-log(base(j))-a[j];
        verify(int(row(j,0))==j,"bad zero row");
    }
 }
};
struct Feature{unsigned id;vector<uint16_t> entries;vector<unsigned> cuts;vector<uint8_t> bins;};
struct Pair{float g=0,h=0;inline void add(const Pair&b){g+=b.g;h+=b.h;}};
struct Node{float g=0,h=0;int n=0;};
constexpr unsigned W=64;
inline double sq(double x){return x*x;}
static void study(const string &root,const string&dst,int group){
 const auto tag=dst+"/"+to_string(group)+".fit";
 if(fs::exists(tag)&&fs::file_size(tag)>0){cout<<"reuse "<<group<<endl;return;}
 vector<Feature> features;
 const int level=dst.back()-'A',inter=level%2;
 const bool anchored=level<2;
 Teacher14 teacher(root,group,inter);
 Prices14 price;
 // Cheap sufficient inputs for a single odds row: no per-event division and no old model output.
 for(int id:{1,2,4,5,6,7,8,9,10,11,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,40,42,43,44,45,46,47,48,49,54,55,56,57,62,63,64,65,66,69,70,71,72,73,74,75,133,140,141,142,143,144,145,146,147,148,149,154,156,157,158,159,164,165,170,171,175,176,181}){
     features.push_back(Feature{unsigned(id)});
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
       if(unsigned(inter)!=x[14])continue;
       Aligned13 z;z.measure(x.data(),group,q);
       int taught=teacher.apply(q,z);
       double soft=(base(taught)+x[236])*.5;
       int seed=anchored?hist14(x.data()):0;
       data.push_back({int(x[1]),float(soft),seed});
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
       Data &x=data[j];double p=base(row(x.m,x.s));
       gradients[j]={float(x.target-p),float(p*(1-p))};
    }
    fill(cell.begin(),cell.end(),0);
    vector<pair<unsigned,unsigned>> selected;
    for(unsigned bit=0;bit<6;bit++){
       unsigned width=1<<bit;array<Pair,W> all{};
       for(unsigned j=0;j<n;j++)all[cell[j]].add(gradients[j]);
       double best=1.0;int id=-1,threshold=-1;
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
    // Exact minimization for a prespecified address and all allowed integer corrections.
    // Identical (base row, preexisting correction, address) triples have a common price.
    int values[W]{};unsigned length=1u<<selected.size();int nz=0;
    constexpr int R=48+6*16, NS=2*R+1;
    vector<int> map(length*512*NS,-1);
    struct Summary{int bin,raw,shift;Aggregate14 v;};
    vector<Summary> dict;dict.reserve(min(n,500000u));
    for(unsigned j=0;j<n;j++){
       auto &x=data[j];verify(abs(x.s)<=R,"correction bounds");
       int &p=map[(cell[j]*512+x.m)*NS+x.s+R];
       if(p<0){p=int(dict.size());dict.push_back({cell[j],x.m,x.s,{}});}
       auto &slot=dict[p].v;slot.total++;slot.one+=x.target;
    }
    double loss[W][33]{};
    for(auto &v:dict){
        for(int off=-16;off<=16;off++){
           auto q=row(v.raw,v.shift+off);
           loss[v.bin][off+16]+=v.v.total*price.a[q]+v.v.one*price.b[q];
        }
    }
    double improvement=0;
    for(unsigned k=0;k<length;k++){
       int best=0;double minimum=loss[k][16];
       for(int off=-16;off<=16;off++){
          double penalty=8.*sq((log(2.)/16)*off);
          double value=loss[k][16+off]+penalty;
          if(value<minimum){best=off;minimum=value;}
       }
       values[k]=best;nz+=best!=0;
       improvement+=loss[k][16]-minimum;
    }
    verify(improvement>=0,"loss increased");
    #pragma omp critical
    cout<<dst.back()<<" group "<<group<<" step "<<it<<" reduction_nats "<<setprecision(11)<<improvement<<" effective "<<nz<<endl;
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
   string dst=root+"/compact14"+key;fs::create_directories(dst);
   #pragma omp parallel for schedule(static)
   for(int g=12;g<=13;g++)study(root,dst,g);
   cout<<"regime "<<key<<" complete"<<endl;
 }
}
