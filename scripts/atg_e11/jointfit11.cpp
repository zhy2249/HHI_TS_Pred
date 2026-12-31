#include "domain11.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include "read.inc"
#include "trail.h"
using namespace e101;

struct Cut11 {uint16_t f,t;int16_t l,r;};
struct Tree {
  Cut11 a[26];int16_t b[26];
  int read(const array<uint16_t,512>& x,int&tests)const{
      int i=0;
      while(i>=0){auto&e=a[i];++tests;i=x[e.f]<=e.t?e.l:e.r;}
      return b[-1-i];
  }
};
struct Learner{
  string name;
  int route=0;int baseScore[20];
  vector<Tree> tree[20];
  void open(const string&base,const string&n,unsigned k){
     route=k;name=n;
     ifstream info(base+"/"+n+"/rules");for(int& b:baseScore)info>>b;verify(info.good(),"constant");
     for(int i=0;i<20;i++){
       ifstream f(base+"/"+n+"/"+to_string(i)+".code");
       int cnt;f>>cnt;verify(f.good()&&cnt>=0&&cnt<=80,"invalid ensemble");
       tree[i].resize(cnt);
       for(auto&t:tree[i]){
         int sz;f>>sz;verify(f.good()&&sz>=2&&sz<=26,"leaves");
         for(int j=0;j<sz-1;j++){auto &v=t.a[j];f>>v.f>>v.t>>v.l>>v.r;verify(v.f<512&&f.good(),"node");}
         for(int j=0;j<sz;j++){f>>t.b[j];verify(f.good(),"leaf");}
       }
     }
  }
};

struct Core {array<uint16_t,240>x;uint16_t y;};
int main(int argc,char**argv){
 verify(argc==2,"input");string base=argv[1];
 const int seq[]={10,13,12,0,1,2,3,4,5,6,7,9,11,16,14,15,17,18,19,8};
 #pragma omp parallel for schedule(dynamic)
 for(int h=0;h<20;h++){
   int g=seq[h];
   string name=to_string(g);
   string dir=base+"/Joint/";
   bool extra=g==10||g==11||g==12||g==13||g==16;
   string label=base+(extra?"/cues/model/":"/teach/")+name+".f32";
   auto raw=readall<Core>(base+"/fit/"+name+".u16");
   auto b=readall<array<uint16_t,96>>(base+"/trail/"+name+".u16");
   auto c=readall<array<uint16_t,128>>(base+"/layer/"+name+".u16");
   auto p=readall<float>(label);size_t n=p.size();
   vector<array<uint8_t,48>> cues;if(extra)cues=readall<array<uint8_t,48>>(base+"/cues/"+name+".u8");
   verify(n==raw.size()&&b.size()==n&&c.size()==n&&(!extra||n==cues.size()),"sample count");
   vector<double>w(n),ref(n);
   for(size_t i=0;i<n;i++){
     double r=(raw[i].x[1]+.5)/512;
     verify(p[i]>0&&p[i]<1,"label");
     ref[i]=1024.*(log(double(p[i])/(1.-p[i]))-log(r/(1-r)));
     w[i]=double(p[i])*(1.-p[i]);
   }
   for(int budget:{8,16,32,64,128}){
     string variant="p"+to_string(budget);
     string o=dir+variant+"/"+name;
     if(fs::exists(o+".ok")&&fs::file_size(o+".code"))continue;
     fs::create_directories(dir+variant);
     Learner a;a.open(base+"/Front",variant,4);
     vector<Tree> trees=a.tree[g];int coeff=trees.size();
     vector<vector<uint8_t>> addr(coeff,vector<uint8_t>(n));
     vector<double>e(n);
     for(size_t i=0;i<n;i++){
        array<uint16_t,512> f{};
        copy(raw[i].x.begin(),raw[i].x.end(),f.begin());
        copy(b[i].begin(),b[i].end(),f.begin()+240);
        copy(c[i].begin(),c[i].end(),f.begin()+336);
        if(extra)copy(cues[i].begin(),cues[i].end(),f.begin()+464);
        int sum=a.baseScore[g];
        for(int j=0;j<coeff;j++){
           auto&t=trees[j];int k=0;
           while(k>=0){auto&d=t.a[k];k=f[d.f]<=d.t?d.l:d.r;}
           addr[j][i]=uint8_t(-1-k);sum+=t.b[-1-k];
        }
        e[i]=ref[i]-sum;
     }
     constexpr double lambda=16;
     ofstream results(o+".csv");
     results<<"kib,group,samples,epoch,sse,regularizer,changed\n"<<setprecision(15);
     double best=1e60;int adjust[80][26]{};
     for(int epoch=0;epoch<=5;epoch++){
        int updates=0;
        for(int pass=0;epoch&&pass<coeff;pass++){
           int j=epoch%2?pass:coeff-1-pass;
           auto&ix=addr[j];auto &t=trees[j];int diff[26]{};
           double den[26]{},num[26]{};
           for(size_t i=0;i<n;i++){int k=ix[i];den[k]+=w[i];num[k]+=w[i]*e[i];}
           for(int k=0;k<26;k++){
             int d=int(round((num[k]-lambda*adjust[j][k])/(den[k]+lambda)));
             if(!d)continue;
             verify(int(t.b[k])+d<32768&&int(t.b[k])+d>=-32768,"coefficient overflow");
             adjust[j][k]+=d;t.b[k]+=d;diff[k]=d;updates++;
           }
           for(size_t i=0;i<n;i++)e[i]-=diff[ix[i]];
        }
        double empirical=0,reg=0;
        for(size_t i=0;i<n;i++)empirical+=e[i]*e[i]*w[i];
        for(auto&z:adjust)for(int d:z)reg+=lambda*d*d;
        verify(empirical+reg<=best+1e-3,"objective increased");
        best=empirical+reg;
        results<<budget<<','<<g<<','<<n<<','<<epoch<<','<<empirical/1048576<<','<<reg/1048576<<','<<updates<<'\n';
     }
     ifstream file(base+"/Front/"+variant+"/"+name+".code");string line;getline(file,line);ofstream output(o+".code");
     output<<coeff<<'\n';
     for(auto&t:trees){
        getline(file,line);int sz=stoi(line);output<<line<<'\n';
        for(int j=1;j<sz;j++){getline(file,line);output<<line<<'\n';}
        getline(file,line);for(int j=0;j<sz;j++)output<<t.b[j]<<' ';output<<'\n';
     }
     output.close();results.close();
     ofstream(o+".ok")<<g<<'\n';
   }
   #pragma omp critical
   cout<<g<<" projected"<<endl;
 }
}

