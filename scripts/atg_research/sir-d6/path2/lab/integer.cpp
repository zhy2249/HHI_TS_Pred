#include "contrast.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"
struct Machine {
 int id,bits;Transfer<false> g8;Transfer<true> g4;State h;
 Machine(int key):id(key),bits(0){}
 Machine(int key,int width,const Plan&p):id(key),bits(width){
  if(bits==4)g4.restore(p);else g8.restore(p);
 }
 int next(const Atom&x,const Event&e,int prior,__m256i&z){
  if(!bits)return id==65535?e.role==37?512:e.u:id==567?x.r:prior;
  return bits==4?g4.query(h,x,z):g8.query(h,x,z);
 }
 void see(const Atom&x,int val,__m256i z){
  if(!bits)return;
  if(bits==4)g4.commit(h,x,z,val);else g8.commit(h,x,z,val);
 }
};
int main(int argc,char**argv){
 if(argc!=2)abort();
 setup();auto v=readPlan("path2/work/locked.list");
 map<string,Plan> q;for(auto&spec:v)q[spec.code]=spec;
 vector<unique_ptr<Machine>>m;
 for(int id:{65535,567,0xd5a4})m.emplace_back(make_unique<Machine>(id));
 for(auto [name,bits,tag]:vector<tuple<string,int,int>>{{"S4",4,0xd614},{"S4",8,0xd618},{"S6",4,0xd624},{"S6",8,0xd628},{"Mix",4,0xd634},{"Flux",8,0xd638},{"Mix",8,0xd648}})m.emplace_back(make_unique<Machine>(tag,bits,q.at(name)));
 Meta item;ifstream in("work/check.txt");while(item.next(in)&&item.id!=stoi(argv[1])){}assert(in);
 Input f(item);Extra s(item);ostringstream os;os<<"path2/work/bits/"<<setw(3)<<setfill('0')<<item.id;string stem=os.str();
 ifstream a(stem+".a4",ios::binary);vector<uint16_t>old(f.n);a.read((char*)old.data(),f.n*2);assert(a&&a.peek()==EOF);
 vector<double>score(m.size(),0.);vector<uint64_t>digest(m.size(),0);vector<unsigned long>payload(m.size(),0);
 ofstream packets(stem+".pack",ios::binary);
 int runs=0;vector<Atom>buff;vector<uint16_t>rows;
 for(unsigned i=0;i<f.n;){
  unsigned j=i+1;while(j<f.n&&f[j].seq==f[i].seq)j++;
  assert(f[i].seq==runs);
  runs++;buff.resize(j-i);rows.resize(j-i);
  for(unsigned t=i;t<j;t++){buff[t-i]={};buff[t-i].set(f[t],s[t]);}
  for(unsigned method=0;method<m.size();method++){
   auto&o=*m[method];o.h.reset();Out w;
   for(unsigned t=i;t<j;t++){
    __m256i carry=_mm256_setzero_si256();auto&x=buff[t-i];
    int r=o.next(x,f[t],old[t],carry),y=f[t].y;
    assert(r>=0&&r<=512);
    rows[t-i]=r;
    if(r==512)w.bypass(y);else w.regular(y,r,nullptr);
    o.see(x,y,carry);score[method]+=price[r][y];digest[method]=digest[method]*11400714819323198485ULL+unsigned(r);
   }
   w.finish();
   pricecheck::Read rd(w.buf);o.h.reset();
   for(unsigned t=i;t<j;t++){
    auto x=buff[t-i];x.y^=1;
    __m256i carry=_mm256_setzero_si256();int r=o.next(x,f[t],old[t],carry);assert(r==rows[t-i]);
    int y=r==512?rd.bypass():rd.regular(r);assert(y==int(f[t].y));o.see(x,y,carry);
   }
   rd.end();
   uint32_t header[]={unsigned(o.id),unsigned(w.buf.size())};
   packets.write((char*)header,8);packets.write((char*)w.buf.data(),w.buf.size());payload[method]+=8*w.buf.size();
  }
  i=j;
 }
 packets.close();assert(packets&&runs==item.frames);
 ofstream file(stem+".csv");file<<"id,n,frames,nominal,payload,digest\n"<<setprecision(16);
 for(unsigned k=0;k<m.size();k++)file<<m[k]->id<<','<<f.n<<','<<runs<<','<<score[k]<<','<<payload[k]<<','<<digest[k]<<'\n';
}
