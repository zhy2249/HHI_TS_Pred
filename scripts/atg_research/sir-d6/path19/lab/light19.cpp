#include "measure18.hpp"
#include "run18.hpp"
using namespace direct18;
struct Skip : Wave{
 int mode=0;
 U high[49]{};
 bool on=false,opening=false,chain=false;
 uint64_t acted=0,saved=0,inside=0;
 const Event* ev=nullptr;const Side* node=nullptr;
 void reset(){
  Wave::reset();on=false;opening=false;chain=false;
 }
 int query(const Event&e,const Side&s){
  assert(!ev);ev=&e;node=&s;
  int t=e.role!=37?e.role:37+epkind(s.line);
  int b=e.role==37?7:max(0,len(min(int(e.r),511-e.r))-1);assert(b<=7);
  opening=!hist.ongoing&&!chain;
  on=opening&&(high[t]>>b&1);
  if(!on&&!chain)return Wave::query(e,s);
  acted+=on;inside+=chain;
  if(mode==1){assert(!chain);Wave::query(e,s);}
  return e.role==37?512:e.r;
 }
 void continue19(const Event&e,const Side&s,int y){
  role=e.role;t=role;assert(!hist.ongoing&&t!=37);writing=false;
   word.set(e,s);assert(!word.pass());
   hist.open(word);
   if(word.kind==1){
    reg=role==31?min(6,int(e.r)/72):7;
    if(role!=31)word.key[11]=pack(reg,s.val[12]);
   }
   same=net.expand(word.in(0));
   for(int i=1;i<5;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   for(int i=6;i<11;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   if(!word.kind)same=_mm256_add_epi16(same,z);
  hist.part=s.val[12];
  auto b=_mm256_add_epi16(same,net.expand(word.in(5)));
  feed=_mm256_add_epi16(b,net.expand(word.in(11)));
  row=record=e.r;correction=fix3::scaleof(word.r)-fix3::scaleof(e.u);
  token=net.alias[word.id];
  hist.finish(row,y);
  stage=0;
  if(!hist.ongoing)net.write<3>(state,word,feed,y,mode==2?0:value9(y),token&511);
  if(hist.ongoing||mode>=3){
   filter.read(word,e,s,t,false,0,0);filter.write(row,record,y,hist.ongoing);
  }
  if(mode>=4)edge.push<0>(t,record,y);
 }
 void commit(int y){
  if(!on){Wave::commit(y);ev=nullptr;return;}
  auto&e=*ev;auto&s=*node;
  bool cont=which(e)>=0&&y&&s.val[12]<7;
  if(mode==1){
   // The same emitted probability, with the unmodified transition computed in full.
   Wave::commit(y);ev=nullptr;return;
  }
  if(e.role==37||(mode==5&&!cont)||(mode==6&&!cont&&(e.r>>8)!=y)){
   Wave::query(e,s);Wave::commit(y);
  }else{
   inside+=cont;
   saved++;
   continue19(e,s,y);
  }
  ev=nullptr;
 }
};
int main(int argc,char**argv){
 assert(argc>=3);setup();auto ss=files("select");
 string name=argv[1];vector<array<U,49>>masks(5);
 ifstream in("path19/work/rules.dat",ios::binary);in.read((char*)masks.data(),49*masks.size());assert(in&&in.peek()==EOF);
 vector<string>lines(ss.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<int(ss.size());k++){
  Study d(ss[k],"select");ostringstream o;o<<setprecision(17);
  for(int n=1;n<argc;n++){
   int code=n==1?0:stoi(argv[n]);int mask=code/10,mode=code%10;
   Skip p;p.prepare(".");p.mode=mode;
   if(code)std::copy(masks.at(mask).begin(),masks.at(mask).end(),p.high);
   Measure m;int fr=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int frame,int q,int y){
    if(frame!=fr){if(fr)m.flush();fr=frame;}
    m.post(q,y,frame==1,e.role==37);
   });
   m.flush();assert(!p.chain&&!p.hist.ongoing);
   o<<ss[k].id<<','<<code<<','<<d.x.n<<','<<p.acted<<','<<p.inside<<','<<p.saved<<','<<h<<','<<m.cost<<','<<m.total<<','<<m.first<<','<<m.ep<<'\n';
  }
  lines[k]=o.str();cerr<<k<<endl;
 }
 string s="i,code,n,acted,inside,saved,hash,cost,payload,first,ep\n";
 for(auto&v:lines)s+=v;p5::save5("path19/tables/"+name+".csv",s.data(),s.size());
}
