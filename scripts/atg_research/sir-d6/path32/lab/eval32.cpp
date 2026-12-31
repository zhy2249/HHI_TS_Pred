#include "bundle32.hpp"
namespace kernel32 {
struct Policy{
 string name;Tune u;
 int16_t k[37][M];int rule;
 void load(string tag,Tune opt,int way){
  name=tag;u=opt;rule=way;
  if(tag=="Slim30"||tag=="Cold30"){
   memset(k,0,sizeof k);
   if(tag=="Slim30")for(int j=0;j<37;j++)memcpy(k[j],root.rates[j].k[0],16);
   return;
  }
  ifstream f(dir+tag+".i16",ios::binary);
  f.read((char*)k,sizeof k);assert(f&&f.peek()==EOF);
  if(way==1)name+="_sep";
  if(way==2)name+="_onlyX";
  if(way==3)name+="_onlyY";
  if(way==4)name+="_cascade";
  if(way==5)name+="_old";
  for(int t=0;t<37;t++){
   if(way==2)memset(k[t]+8,0,8);
   if(way==3)memset(k[t],0,16);
   if(way==5)memcpy(k[t],root.rates[t].k[0],16);
  }
 }
};
struct Track{
 __m128i d[37]{};int16_t v[37][4][128]{};
 Measure length;long long first=0;int frame=0;
 void start(){
  if(frame){length.flush();if(frame==1)first=length.total;}
  frame++;memset(d,0,sizeof d);memset(v,0,sizeof v);
 }
 inline void post(const Policy&law,const Event32&z){
  int g=z.role;
  auto x=_mm_loadu_si128((const __m128i*)z.obs);
  auto a=_mm_mulhrs_epi16(d[g],_mm_set1_epi16(8192));
  int l=step28::dot(_mm_madd_epi16(x,a)),p=0;
  int16_t*active[4];
  for(int j=0;j<law.u.cells;j++){active[j]=&v[g][j][select32(z,law.u,j)];p+=*active[j];}
  auto row=[&](int shift){return step28::row(z.raw,z.low+((shift+32)>>6));};
  int q=row(l+p*16);int w=q,t=q;
  if(law.rule==1||law.rule==4)w=row(l);
  if(law.rule==1)t=row(p*16);
  length.post(q,z.y,frame==1,false);
  auto k=_mm_loadu_si128((const __m128i*)law.k[g]);
  auto b=_mm_mulhrs_epi16(_mm_slli_epi16(x,4),k);
  auto e=_mm_set1_epi16(32*(1024*z.y-2*w-1));
  d[g]=_mm_adds_epi16(d[g],_mm_mulhrs_epi16(b,e));
  int err=1024*z.y-2*t-1;
  for(int j=0;j<law.u.cells;j++){
   int delta=(((law.k[g][8+j]+16)>>5)*err+512)>>10;
   *active[j]=clamp(*active[j]+delta,-32768,32767);
  }
 }
};
void evaluate(string in,string output){
 kernel32::init();auto ls=files("select");
 vector<Policy> arms;
 arms.emplace_back().load("Cold30",Tune{},0);arms.emplace_back().load("Slim30",Tune{},0);
 ifstream f(dir+in+".txt");string key;Tune mode{};int pass;
 while(f>>key>>mode.axes>>mode.cells>>mode.src>>mode.reduce>>mode.cut>>pass){
  arms.emplace_back().load(key+"_"+to_string(pass),mode,0);
  if(key=="Mixed"||key=="Direct")for(int i=1;i<=5;i++)arms.emplace_back().load(key+"_"+to_string(pass),mode,i);
 }
 vector<string>txt(ls.size());double t=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];vector<Track>scans(arms.size());
  visit(m,"select",[&](const Event&e,const Event32*z,bool head){
   if(head)for(auto&v:scans)v.start();
   if(!z){for(auto&v:scans)v.length.post(512,e.y,e.seq==0,true);return;}
   for(int j=0;j<arms.size();j++)scans[j].post(arms[j],*z);
  });
  ostringstream ss;ss<<setprecision(15);
  for(int j=0;j<scans.size();j++){
   auto&v=scans[j];v.start();auto&b=v.length;
   ss<<m.id<<','<<arms[j].name<<','<<b.digest<<','<<b.total<<','<<b.cost<<','<<v.first<<'\n';
  }
  txt[i]=ss.str();if(i%8==0)cerr<<i<<' '<<omp_get_wtime()-t<<endl;
 }
 string r="i,label,digest,payload,nominal,first\n";for(auto&s:txt)r+=s;
 p5::save5("path32/tables/"+output+".csv",r.data(),r.size());
}
}
int main(int argc,char**argv){assert(argc==3);kernel32::evaluate(argv[1],argv[2]);}
