// Exact integer trajectory of each predictor, with independent carry and completion.
#include "observed.hpp"
#include <map>
using namespace exp85;
#include "writer.inc"

struct Features {
 array<uint16_t,180> raw{};
 inline static map<string,int> ids;
 inline static int dimensions[180]{};
 void init(const Witness&w,const States&st,bool first){
   const auto &p=w.p;const auto &e=p.evidence;const auto &a=p.a;
   const unsigned c=w.c,g=w.g,r=w.r,q=w.e4;const int d=w.d;
   int index=0;
   auto put=[&](const char *name,int dim,unsigned z){
     if(z>=unsigned(dim))throw runtime_error("range "+string(name));
     if(first){ids[name]=index;dimensions[index]=dim;}
     raw[index++]=z;
   };
   #include "fields.inc"
 }
};
struct Factor {
 int l=0,h=-1,k=1;vector<pair<int,int>> cuts;
 vector<int> t;
 int calc(const Features &x)const{if(!cuts.empty()){unsigned v=0;for(unsigned j=0;j<cuts.size();j++)v|=unsigned(x.raw[cuts[j].first]>cuts[j].second)<<j;return t[v];}return t[x.raw[l]*k+(h<0?0:x.raw[h])];}
};
using Tables=array<vector<Factor>,NUM>;
map<char,Tables> laws;
void readTables(string file){
 ifstream in(file);string family,x,y;int g,i,n;
 while(in>>family>>g>>i>>x>>y>>n){
   char label=family=="raw"?'R':family=="blend"?'B':family=="tail"?'T':family[0];
   Factor v;v.l=Features::ids.at(x);
   if(y!="_"){v.h=Features::ids.at(y);v.k=Features::dimensions[v.h];}
   verify(n==Features::dimensions[v.l]*v.k,"shape");
   v.t.resize(n);for(auto &z:v.t)in>>z;
   auto &parts=laws[label][g];
   verify(int(parts.size())==i,"table index");parts.push_back(v);
 }
}
void readBinary(const string &file){
 ifstream in(file);string tag;int g,j,m;
 while(in>>tag>>g>>j>>m) {
    Factor v;string name;int cut;
    for(int a=0;a<m;a++){in>>name>>cut;v.cuts.emplace_back(Features::ids.at(name),cut);}
    v.t.resize(1<<m);for(int &x:v.t)in>>x;
    auto &list=laws[tag[0]][g];verify(int(list.size())==j,"bad cut list");list.push_back(v);
 }
}
struct Rule{
 char type;
 int rounds,adapt;
 vector<Factor> table;
 void parse(const string&s,int g){
    type=s[0];rounds=s[1]-48;adapt=s[2]-48;
    if(rounds){
       const auto &h=laws.at(type).at(g);
       table.assign(h.begin(),h.begin()+min<int>(rounds,h.size()));
    }
 }
 unsigned apply(const Witness &w,const States &st,const Features &x,Atg83::Cell *cells)const{
   if(type=='C')return w.r;
   if(type=='H')return w.f;
   if(type=='A')return w.b;
   unsigned v=w.e4,prior=w.e4;
   if(type=='F'||type=='T'){v=w.u;prior=w.b;}
   else if(type=='I'){v=w.r;prior=w.r;}
   else if(type=='D'){v=row(w.r,AtgE4::delta(w.c,w.p.history,1));prior=v;}
   else if(type=='Y'){v=row(w.r,AtgE4::delta(w.c,w.p.history,2));prior=v;}
   else if(type=='S')v=w.b;
   if(rounds){
     int d=0;for(const auto&t:table)d+=t.calc(x);
     const bool fused=type=='X'||type=='Z'||type=='J'||type=='G';
     v=fused?row(w.r,d+w.d):row(v,d);
   }
   if(type!='E' && w.c==1223 && w.p.a.mask==8 && type!='F' && type!='T')v=0;
   if(!adapt)return v;
   unsigned slot=0;bool mirror=false;
   if(adapt==2)slot=polarity(int(prior)-int(w.r));
   if(adapt==3)slot=w.r>>7;
   if(adapt==4)mirror=v>=256;
   if(adapt==5)slot=(w.d!=0)+(w.d>0);
   if(adapt==6)slot=polarity(int(st.used[0])-int(st.used[1]));
   if(adapt==7)slot=polarity(int(v)-int(w.r));
   if(adapt==8)slot=(w.c&3);
   if(adapt==9)slot=(w.r>>8)+2u*(unsigned(w.p.a.plane)>1);
   auto &cell=cells[slot];int d=cell.delta;
   cell.add(mirror?511-v:v,w.y^unsigned(mirror));return row(v,mirror?-d:d);
 }
};
struct Model{string name;Rule rules[NUM];Rule alt[NUM];bool emit=false,split=false;};
struct Cost {
 unsigned n=0,chg=0;
 double nominal=0,integer=0;
 void add(int r,int q,int y,double e){n++;chg+=r!=q;nominal+=ll(q,y);integer+=e;}
};
struct Track{Out out;Cost all,groups[NUM];Atg83::Cell cells[NUM][4];vector<Raw> events;};
int main(int argc,char**argv){
 string dir=argv[1],set=argv[2],dest=dir+"/"+argv[3];
 fs::create_directories(dest);
 Witness dummy;Features initial;initial.init(dummy,States{},true);
 readTables(dir+"/factors.txt");readBinary(dir+"/binary.txt");readBinary(dir+"/logits.txt"); laws['G']=laws['B'];
 if(fs::exists(dir+"/more.txt"))readTables(dir+"/more.txt");
 vector<Model> alg;
 ifstream spec(argv[4]);string line;
 while(getline(spec,line))if(!line.empty() && line[0]!='#'){
    istringstream ss(line);Model a;ss>>a.name;
    if(a.name[0]=='+'){a.emit=true;a.name.erase(0,1);}
    string law;int g=0;
    while(ss>>law){verify(g<20&&(law.size()==3||law.size()==7),"bad rule");a.rules[g].parse(law.substr(0,3),g);if(law.size()>3)a.split=true;a.alt[g].parse(law.size()>3?law.substr(4):law,g);++g;}
    if(g==1)for(int k=1;k<20;k++)a.rules[k].parse(law,k);
    else verify(g==20,"rule count");
    alg.push_back(a);
 }
 verify(!alg.empty() && alg[0].name=="current","Current first");
 ofstream frames(dest+"/frames.csv"),groups(dest+"/groups.csv");
 frames<<"role,case,i,model,n,changes,nominal,integer,ep,bytes\n";groups<<"role,case,i,model,g,name,n,changes,nominal,integer\n";
 frames<<setprecision(15);groups<<setprecision(15);
 for(auto &case0:cases(dir,set)){
   cout<<case0.key<<endl;
   for(int i=0;i<case0.frames;++i){
      Picture fr(dir,case0.key,i);Witness w;
      vector<Track> state(alg.size());size_t j=0;int ep=0;
      for(auto e:fr.events){
         if(e.ctx==65535)break;
         if(e.ctx==65534){
            w.p.ep(e.x,1);++ep;
            for(unsigned k=0;k<alg.size();++k){state[k].out.bypass(e.x);if(alg[k].emit)state[k].events.push_back(e);}
            continue;
         }
         const States&st=fr.sts[j];w.before(fr,j++,e);Features z;z.init(w,st,false);
         for(unsigned k=0;k<alg.size();++k){
             auto &v=state[k];const auto& m=alg[k];
             unsigned q=(m.split && w.p.a.inter ? m.alt[w.g]:m.rules[w.g]).apply(w,st,z,v.cells[w.g]);
             auto c=e;double price=v.out.regular(e.x,q,&c);
             if(k==0 && (c.v!=e.v||c.lps!=e.lps))throw runtime_error("wrong Current");
             if(m.emit)v.events.push_back(c);
             v.groups[w.g].add(w.r,q,w.y,price);v.all.add(w.r,q,w.y,price);
         }
         w.after();
      }
      verify(j==fr.view.size(),"size mismatch");
      for(unsigned k=0;k<alg.size();++k){
         auto &v=state[k];auto &m=alg[k];
         auto end=fr.events.back();end.v=v.out.v;v.out.finish();
         verify(fabs(v.all.integer+ep+log2(double(end.v)/2)-v.out.k-log2(510./256))<.0001,"drift");
         if(!k)verify(v.out.buf==take<uint8_t>(fr.prefix+".rbsp"),"Current mismatch");
         if(m.emit){
            string s=dest+"/"+case0.key+"/"+m.name;
            fs::create_directories(s);v.events.push_back(end);
            store(s+"/"+to_string(i)+".ev",v.events);store(s+"/"+to_string(i)+".rbsp",v.out.buf);
         }
         string key=case0.role+","+case0.key+","+to_string(i)+","+m.name+",";
         frames<<key<<v.all.n<<','<<v.all.chg<<','<<v.all.nominal<<','<<v.all.integer<<','<<ep<<','<<v.out.buf.size()<<'\n';
         for(unsigned g=0;g<20;g++){
             const auto&h=v.groups[g];
             groups<<key<<g<<','<<names[g]<<','<<h.n<<','<<h.chg<<','<<h.nominal<<','<<h.integer<<'\n';
         }
      }
   }
 }
}
