// Exact arithmetic replay using the Current carry convention, not nominal additions.
#include "probe.hpp"
#include "model.hpp"
#include <filesystem>
#include <iomanip>
#include <sstream>
#include <map>
using namespace std;
using namespace e8;
#include "extend.inc"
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
#include "cal.hpp"
struct Candidate{
 unsigned method=0;
 string name;
 Policy law;
 bool emit=false;
};
struct Score:Pay{ Calibration cal;Out out;Pay groups[G]; vector<Raw> trace;};
int main(int argc,char**argv){
 if(argc<5)throw runtime_error("score RUN COHORT DIR TABLE ... [+table to emit]");
 string root=argv[1],dest=root+"/"+argv[3];
 fs::create_directories(dest);core.read(root+"/base.tbl");teacher83.read(root+"/selected.tbl");
 vector<Candidate> alg;
 for(int a=4;a<argc;a++){
   string n=argv[a];bool emit=n[0]=='+';
   if(emit)n.erase(0,1);
   Candidate z;z.name=n;if(n.size()>2 && n[1]=='_' && n[0]>='1' && n[0]<='3'){z.method=n[0]-'0';n=n.substr(2);}z.law.read(root+"/"+n+".tbl");z.emit=emit;alg.push_back(z);
 }
 if(alg[0].name!="current")throw runtime_error("first policy must be Current");
 ofstream frames(dest+"/frames.csv"),by(dest+"/groups.csv");
 frames<<"role,case,i,model,reg,changed,nll,integer,ep,terminal,lastWidth,shifts,pad,bits\n";
 by<<"role,case,i,model,group,n,changed,nll,integer\n";
 frames<<setprecision(15);by<<setprecision(15);
 ifstream input(root+"/"+argv[2]+".txt");string role,name;int len;
 while(input>>role>>name>>len){
   cout<<name<<endl;
   for(int i=0;i<len;i++){
     string pre=root+"/data/"+name+"/"+to_string(i);
     auto src=take<Raw>(pre+".ev");auto ev=take<Evidence>(pre+".extra");auto maps=take<View>(pre+".view");
     Flow state83{};Path path{};unsigned j=0,epcnt=0;vector<Score> state(alg.size());
     for(auto x:src){
        if(x.ctx==65535)break;
        if(x.ctx==65534){
          path.ep(x.x);epcnt++;
          for(unsigned k=0;k<alg.size();k++){
             state[k].out.bypass(x.x);
             if(alg[k].emit)state[k].trace.push_back(x);
          }
          continue;
        }
        unsigned c=x.ctx,r=x.st>>6,y=x.x,g=family(c);int d=path.adjust(c);
        auto a=maps.at(j++);Features f(path,c,r,a,d);
        const unsigned base=teacher83.eval(c,r,d,f);
        Features now=f;state83.begin(a.node,a.tu);extend(now,a,ev.at(j-1),base,c,g,state83,r);state83.commit(g,r,base,y);
        for(unsigned k=0;k<alg.size();k++){
           auto &z=state[k];auto &al=alg[k];
           const bool old=al.name=="current"||al.name=="e41"||al.name=="selected";
           unsigned q=old ? al.law.eval(c,r,d,f) : al.law.eval(c,base,0,now);
           if(al.method){int h=z.cal.before(g,r,base,q,al.method);q=core.row(q,h);z.cal.commit(y);}
           Raw check=x;
           double real=z.out.regular(y,q,&check);
           if(!k && (x.v!=check.v||x.lps!=check.lps))throw runtime_error("Current mismatch");
           if(al.emit)z.trace.push_back(check);
           z.update(real,y,r,q);z.groups[g].update(real,y,r,q);
        }
        path.push(c,r,a,y);
     }
     if(src.back().ctx!=65535||!src.back().x||j!=maps.size())throw runtime_error("terminal");
     for(unsigned k=0;k<alg.size();k++){
        auto &z=state[k];auto &al=alg[k];auto &u=z.out;
        unsigned width=u.v;double term=log2(double(u.v)/2);
        if(!k && src.back().v!=width)throw runtime_error("termination width");
        u.finish();
        if(fabs(z.integer+epcnt+term-u.k-log2(510./256))>1.e-4)throw runtime_error("price drift");
        if(!k && u.buf!=take<uint8_t>(pre+".rbsp"))throw runtime_error("original payload mismatch");
        if(al.emit){
           string dir=dest+"/"+name+"/"+al.name;
           fs::create_directories(dir);
           Raw trm=src.back();trm.v=width;z.trace.push_back(trm);
           store(dir+"/"+to_string(i)+".ev",z.trace);store(dir+"/"+to_string(i)+".rbsp",u.buf);
        }
        auto key=role+","+name+","+to_string(i)+","+al.name+",";
        frames<<key<<z.n<<","<<z.changed<<","<<z.nominal<<","<<z.integer<<","<<epcnt<<","<<term<<","<<width<<","<<u.k<<","<<u.buf.size()*8-u.k-2<<","<<u.buf.size()*8<<"\n";
        for(unsigned g=0;g<G;g++){
           const auto &a=z.groups[g];
           by<<key<<GNAME[g]<<","<<a.n<<","<<a.changed<<","<<a.nominal<<","<<a.integer<<"\n";
        }
     }
   }
 }
 if(!frames||!by)throw runtime_error("write fail");
}
