// Exact arithmetic replay using the Current carry convention, not nominal additions.
#include "probe.hpp"
#include "model.hpp"
#include <filesystem>
#include <iomanip>
#include <sstream>
#include <map>
using namespace std;
using namespace e8;
namespace fs=std::filesystem;
struct Out {
 unsigned low=0,v=510,cached=255,queue=0;int left=23;long long k=0;
 vector<uint8_t> buf;
 void bits(unsigned n){
   k+=n;left-=int(n);
   if(left>=12)return;
   unsigned lead=low>>(24-left);
   left+=8; low&=(~0u)>>left;
   if(lead==255){queue++;return;}
   if(queue){
     unsigned carry=lead>>8;
     buf.push_back(uint8_t(cached+carry));
     while(queue>1){buf.push_back(uint8_t(255+carry));queue--;}
   }
   cached=lead&255;queue=1;
 }
 void bypass(int x){low=2*low+x*v;bits(1);}
 double regular(int x,unsigned row,Raw *z){
   unsigned lp=1+((v*min(row,511-row))>>9),save=v;
   if(z){z->v=v;z->lps=lp;}
   unsigned u=0;
   if(unsigned(x)==(row>>8)){u=v-lp;unsigned n=u<256;v=u<<n;low<<=n;bits(n);}
   else{u=lp;unsigned n=min(6u,8u-(31u-__builtin_clz(lp)));low=(low+v-lp)<<n;v=u<<n;bits(n);}
   if(v<64||v>510)throw runtime_error("width closure");
   return log2(double(save)/u);
 }
 void finish(){
   low=(low+v-2)<<7;v=256;bits(7);
   unsigned carry=low>>(32-left);
   if(carry>1||(!queue&&carry))throw runtime_error("carry");
   if(queue)buf.push_back(uint8_t(cached+carry));
   while(queue>1){buf.push_back(uint8_t(255+carry));queue--;}
   if(carry)low-=1u<<(32-left);
   int n=25-left,p=(8-n%8)%8;
   unsigned w=(((low>>8)<<1)|1)<<p;
   for(int i=n+p;i;i-=8)buf.push_back(uint8_t(w>>(i-8)));
   if((long long)buf.size()!=(k+9)/8)throw runtime_error("size");
 }
};
template<class T>vector<T> take(string p){
 ifstream f(p,ios::binary|ios::ate);if(!f||f.tellg()<=0||size_t(f.tellg())%sizeof(T))throw runtime_error("invalid file "+p);
 vector<T>x(size_t(f.tellg())/sizeof(T));
 f.seekg(0);f.read((char*)x.data(),x.size()*sizeof(T));if(!f)throw runtime_error("read error");return x;
}
template<class T>void store(const string& path,const vector<T>&x){
 ofstream f(path,ios::binary);f.write((char*)x.data(),sizeof(T)*x.size());if(!f)throw runtime_error("write error");
}
struct Pay {
 uint64_t n=0,changed=0;
 double nominal=0,integer=0;
 void update(double real,int y,int r,int q){n++;nominal+=core.ll[q][y];changed+=(q!=r);integer+=real;}
};
struct Candidate{
 string name;
 Policy law;
 bool emit=false;
};
struct Score:Pay{Out out;Pay groups[G]; vector<Raw> trace;};
#include "share.h"
int main(int argc,char**argv){
 if(argc!=4)throw runtime_error("share ROOT LIST DEST");
 string root=argv[1],dest=root+"/"+argv[3];
 fs::create_directories(dest);core.read(root+"/base.tbl");
 Policy model;model.read(root+"/selected.tbl");
 ofstream frames(dest+"/mix.csv");
 frames<<"case,i,reg,anchor,e41,selected,share,quantity,upper,margin\n";
 frames<<setprecision(15);
 ifstream input(root+"/"+argv[2]+".txt");string role,name;int len;
 while(input>>role>>name>>len){
   for(int i=0;i<len;i++){
     string pre=root+"/data/"+name+"/"+to_string(i);
     auto src=take<Raw>(pre+".ev");auto maps=take<View>(pre+".view");
     Path path{};unsigned j=0;
     Share mix;
     Out state[4];double err=0,price[20][4]{},total=0;
     for(auto x:src){
        if(x.ctx==65535)break;
        if(x.ctx==65534){path.ep(x.x);for(auto &z:state)z.bypass(x.x);continue;}
        unsigned c=x.ctx,r=x.st>>6,y=x.x,g=family(c);int d=path.adjust(c);
        auto a=maps.at(j++); Features f(path,c,r,a,d);
        unsigned rows[4]={r,core.row(r,d),model.eval(c,r,d,f),0};
        rows[3]=mix.choose(g,state[3].v,rows);
        for(int h=0;h<4;h++){
          if(h<3&&state[h].v!=mix.v[h])throw runtime_error("expert width mismatch");
          double z=state[h].regular(y,rows[h],nullptr);
          price[g][h]+=z;
          if(h==3){
             err+=z+log2(double(y?mix.one:mix.all-mix.one)/mix.all);
             total+=z;
          }
        }
        mix.observe(g,y);
        path.push(c,r,a,y);
     }
     double upper=err+j*log2(1.+2./mix.W);
     for(auto &z:price)if(z[0]>0)upper+=min({z[0]+3,z[1]+3,z[2]+log2(4./3)});
     if(upper+1.e-5<total)throw runtime_error("certificate");
     for(auto &s:state)s.finish();
     if(state[0].buf!=take<uint8_t>(pre+".rbsp"))throw runtime_error("Current mismatch");
     if(j!=maps.size()||src.back().ctx!=65535||!src.back().x)throw runtime_error("terminal");
     string dir=dest+"/"+name;
     fs::create_directories(dir);
     store(dir+"/"+to_string(i)+".rbsp",state[3].buf);
     frames<<name<<","<<i<<","<<j;
     for(auto &s:state)frames<<","<<s.buf.size()*8;
     frames<<","<<err<<","<<upper<<","<<upper-total<<"\n";
   }
   cout<<name<<endl;
 }
}
