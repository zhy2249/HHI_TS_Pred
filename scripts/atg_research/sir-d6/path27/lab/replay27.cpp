#include "driver21.hpp"
#include "positions12.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"

#include "joined24.hpp"
#include "joined27.hpp"
#include <type_traits>
namespace replay23{
using namespace std;
struct Tape:route21::Tape{
 template<int Variant,typename Engine>inline int score23(Engine&p,Event e,const Side&s,int n)const{
  if(e.role!=37){
   int g=st2::family[e.c],sub=prior16::task(g,e.role),left=0,right=0;
   auto*q=(prior16::obtain[g]?data->extra:data->kept).v.data()+offset[n];
   for(int i=0;i<prior16::width[g];i++){
    if(q[i]==255)continue;
    int j=t.start[g]+i;
    int a=model[0][j][q[i]];
    int v=t.rows[j].bias+t.rows[j].m[sub]*a;
    if(signs.mask[g][i]<0)right+=v;else left+=v;
   }
   p.amount=clamp(left+right,-192,192);
   p.secondary=clamp(left-right,-192,192);
   e.r=0;
  }
  return p.query(e,s);
 }
};
}
struct Machine{
 joined24::Engine<18> baseline;
 replay23::Tape tape;int scan=0;
 joined27::Engine<16,4> Twin27;
 joined27::Engine<16,3> Cell27;
 joined27::Engine<32,4> Joint27;
 joined27::Engine<32,3> Pair27;
 vector<node5::Position> pos;
 positions12::Prepared direct;
 size_t a=0;
 int now=0;
 Machine(const string&path,const string&node):pos(node5::readnode(node)){
 baseline.load18(path+"/path24/work/Joint24.bin",path);
 Twin27.load18(path+"/path27/work/Twin27.bin",path,9729193730045221778ULL,0,0,2839978077399141329ULL);
 Cell27.load18(path+"/path27/work/Cell27.bin",path,12757449489123333077ULL,0,0,2839978077399141329ULL);
 Joint27.load18(path+"/path27/work/Joint27.bin",path,11080366094656029008ULL,0,0,2839978077399141329ULL);
 Pair27.load18(path+"/path27/work/Pair27.bin",path,16913842575583057830ULL,0,0,2839978077399141329ULL);
 }
 void reset(unsigned begin,int f){
  a=direct.count.at(f);
  baseline.reset();Twin27.reset();Cell27.reset();Joint27.reset();Pair27.reset();
  now=lower_bound(pos.begin(),pos.end(),begin,[](auto&a,unsigned b){return a.at<b;})-pos.begin();
  assert(now<int(pos.size())&&pos[now].at==begin);
 }
 void enter(unsigned index,int code){scan=int(index);
  if(now<int(pos.size())&&pos[now].at==index){
   if(code==0xd6b4)baseline.begin(pos[now]);
   if(code==0xd6e1)Twin27.begin(pos[now]);
   if(code==0xd6e2)Cell27.begin(pos[now]);
   if(code==0xd6e3)Joint27.begin(pos[now]);
   if(code==0xd6e4)Pair27.begin(pos[now]);
   now++;
  }
 }
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;

  if(e.role==37&&(z.line==4160||z.line==4648)){
   auto r=direct.v.at(a++);
   if(method==0xd6b4)r.feed(baseline);
   else if(method==0xd6e1)r.feed(Twin27);
   else if(method==0xd6e2)r.feed(Cell27);
   else if(method==0xd6e3)r.feed(Joint27);
   else if(method==0xd6e4)r.feed(Pair27);
  }
  if(method==0xd6b4)return tape.score23<0>(baseline,e,z,scan);
  if(method==0xd6e1)return tape.score23<1>(Twin27,e,z,scan);
  if(method==0xd6e2)return tape.score23<1>(Cell27,e,z,scan);
  if(method==0xd6e3)return tape.score23<1>(Joint27,e,z,scan);
  if(method==0xd6e4)return tape.score23<1>(Pair27,e,z,scan);
  throw runtime_error("unknown identity");
 }
 void update(int method,int y){
  if(method==0xd6b4)baseline.commit(y);
  else if(method==0xd6e1)Twin27.commit(y);
  else if(method==0xd6e2)Cell27.commit(y);
  else if(method==0xd6e3)Joint27.commit(y);
  else if(method==0xd6e4)Pair27.commit(y);
 }
};
int main(int argc,char**argv){
 assert(argc==7||argc==8);setup();
 int mid[7]={65535,567,0xd6b4,0xd6e1,0xd6e2,0xd6e3,0xd6e4};
 Meta item;ifstream in(argc==8?argv[7]:"work/check.txt");while(item.next(in)&&item.id!=stoi(argv[1])){}assert(in);
 Input f(item);Extra side(item);Machine m(argv[2],argv[4]);m.tape.load(argv[2],item,f,argv[6]);string stem=argv[3];m.direct.load12(argv[5],f,side);assert(m.direct.count.size()==1+size_t(item.frames));
 double score[7]{};uint64_t digest[7]{},payload[7]{},ep[7]{},epmove[7]{};
 ofstream packets(stem+".pack",ios::binary);int runs=0;
 for(unsigned i=0;i<f.n;){
  unsigned j=i+1;while(j<f.n&&f[j].seq==f[i].seq)j++;
  assert(f[i].seq==runs);runs++;vector<uint16_t>rows(j-i);
  for(int k=0;k<7;k++){
   int id=mid[k];m.reset(i,runs-1);Out w;
   for(unsigned t=i;t<j;t++){
    assert(bool(side[t].flag&32)==(t==i));
    m.enter(t,id);int r=m.next(id,f[t],side[t]),y=f[t].y;
    assert(r>=0&&r<=512);
    rows[t-i]=r;ep[k]+=f[t].role==37;epmove[k]+=f[t].role==37&&r!=512;
    if(r==512)w.bypass(y);else w.regular(y,r,nullptr);
    m.update(id,y);score[k]+=price[r][y];digest[k]=digest[k]*11400714819323198485ULL+unsigned(r);
   }
   w.finish();pricecheck::Read rd(w.buf);m.reset(i,runs-1);
   for(unsigned t=i;t<j;t++){
    Event e=f[t];e.y^=1;
    m.enter(t,id);int r=m.next(id,e,side[t]);assert(r==rows[t-i]);
    int y=r==512?rd.bypass():rd.regular(r);
    assert(y==int(f[t].y));m.update(id,y);
   }
   if(id!=65535&&id!=567)assert(m.a==m.direct.count.at(runs));
   rd.end();uint32_t header[]={unsigned(id),unsigned(w.buf.size())};
   packets.write((char*)header,8);packets.write((char*)w.buf.data(),w.buf.size());payload[k]+=8*w.buf.size();
  }
  i=j;
 }
 packets.close();assert(packets&&runs==item.frames);
 ofstream file(stem+".csv");file<<"id,n,frames,nominal,payload,digest,ep,converted\n"<<setprecision(16);
 for(int k=0;k<7;k++)file<<mid[k]<<','<<f.n<<','<<runs<<','<<score[k]<<','<<payload[k]<<','<<digest[k]<<','<<ep[k]<<','<<epmove[k]<<'\n';
}

