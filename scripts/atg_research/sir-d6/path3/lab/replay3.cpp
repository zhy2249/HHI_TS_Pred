#include "runtime.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"
struct Machine{
 Online<false> big;
 Online<true> small;
 Transfer<false> prev;
 State s;Atom a{};__m256i carry{};
 Machine(const string&folder){
  big.load(folder);small.load(folder);
  prev.restore({"Flux","",4,0,1.f});
 }
 void reset(){big.reset();small.reset();s.reset();}
 int next(int mid,const Event&e,const Side&z){
  if(mid==65535)return e.role==37?512:e.u;
  if(mid==567)return e.role==37?512:e.r;
  if(mid==0xd638){a.set(e,z);int shift=0;return prev.query(s,a,carry,shift);}
  if(mid==0xd683)return big.query(e,z);
  assert(mid==0xd643);return small.query(e,z);
 }
 void update(int mid,int y){
  if(mid==0xd683)big.commit(y);
  else if(mid==0xd643)small.commit(y);
  else if(mid==0xd638)prev.commit(s,a,carry,y);
 }
};
int main(int argc,char**argv){
 assert(argc==4);setup();
 int mid[5]={65535,567,0xd638,0xd683,0xd643};
 Meta item;ifstream in("work/check.txt");while(item.next(in)&&item.id!=stoi(argv[1])){}assert(in);
 Input f(item);Extra side(item);Machine m(argv[2]);string stem=argv[3];
 double score[5]{};uint64_t digest[5]{},payload[5]{},ep[5]{},epmove[5]{};
 ofstream packets(stem+".pack",ios::binary);int runs=0;
 for(unsigned i=0;i<f.n;){
  unsigned j=i+1;while(j<f.n&&f[j].seq==f[i].seq)j++;
  assert(f[i].seq==runs);runs++;vector<uint16_t>rows(j-i);
  for(int k=0;k<5;k++){
   int id=mid[k];m.reset();Out w;
   for(unsigned t=i;t<j;t++){
    assert(bool(side[t].flag&32)==(t==i));
    int r=m.next(id,f[t],side[t]),y=f[t].y;
    assert(r>=0&&r<=512);
    rows[t-i]=r;ep[k]+=f[t].role==37;epmove[k]+=f[t].role==37&&r!=512;
    if(r==512)w.bypass(y);else w.regular(y,r,nullptr);
    m.update(id,y);score[k]+=price[r][y];digest[k]=digest[k]*11400714819323198485ULL+unsigned(r);
   }
   w.finish();pricecheck::Read rd(w.buf);m.reset();
   for(unsigned t=i;t<j;t++){
    Event e=f[t];e.y^=1;
    int r=m.next(id,e,side[t]);assert(r==rows[t-i]);
    int y=r==512?rd.bypass():rd.regular(r);
    assert(y==int(f[t].y));m.update(id,y);
   }
   rd.end();uint32_t header[]={unsigned(id),unsigned(w.buf.size())};
   packets.write((char*)header,8);packets.write((char*)w.buf.data(),w.buf.size());payload[k]+=8*w.buf.size();
  }
  i=j;
 }
 packets.close();assert(packets&&runs==item.frames);
 ofstream file(stem+".csv");file<<"id,n,frames,nominal,payload,digest,ep,converted\n"<<setprecision(16);
 for(int k=0;k<5;k++)file<<mid[k]<<','<<f.n<<','<<runs<<','<<score[k]<<','<<payload[k]<<','<<digest[k]<<','<<ep[k]<<','<<epmove[k]<<'\n';
}

