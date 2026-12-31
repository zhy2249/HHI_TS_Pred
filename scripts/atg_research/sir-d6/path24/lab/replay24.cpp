#include "driver21.hpp"
#include "positions12.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"

#include "link23.hpp"
#include "link24.hpp"
#include <type_traits>
namespace replay23{
using namespace std;
struct Tape:route21::Tape{
 int8_t compact[354][64];
 void load(const string&root,const Meta&m,const Input&x,const string&path){
  route21::Tape::load(root,m,x,path);
  ifstream f(root+"/path23/work/Prior168.data",ios::binary);f.read((char*)compact,sizeof compact);assert(f&&f.peek()==EOF);
 }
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
   if constexpr(Variant==0)e.r=prior16::predict(e.u,p.amount);
   else e.r=0;
  }
  return p.query(e,s);
 }
};
}
struct Machine{
 link23::Engine<16,1,1,1> baseline;
 replay23::Tape tape;int scan=0;
 link24::Engine<2> Axis24;
 link24::Engine<7> Fold24;
 link24::Engine<10> Band24;
 link24::Engine<18> Joint24;
 vector<node5::Position> pos;
 positions12::Prepared direct;
 size_t a=0;
 int now=0;
 Machine(const string&path,const string&node):pos(node5::readnode(node)){
 baseline.load18(path+"/path23/work/core42P.bin",path);
 Axis24.load18(path+"/path24/work/Axis24.bin",path);
 Fold24.load18(path+"/path24/work/Fold24.bin",path);
 Band24.load18(path+"/path24/work/Band24.bin",path);
 Joint24.load18(path+"/path24/work/Joint24.bin",path);
 }
 void reset(unsigned begin,int f){
  a=direct.count.at(f);
  baseline.reset();Axis24.reset();Fold24.reset();Band24.reset();Joint24.reset();
  now=lower_bound(pos.begin(),pos.end(),begin,[](auto&a,unsigned b){return a.at<b;})-pos.begin();
  assert(now<int(pos.size())&&pos[now].at==begin);
 }
 void enter(unsigned index,int code){scan=int(index);
  if(now<int(pos.size())&&pos[now].at==index){
   if(code==0xd6a1)baseline.begin(pos[now]);
   if(code==0xd6b1)Axis24.begin(pos[now]);
   if(code==0xd6b2)Fold24.begin(pos[now]);
   if(code==0xd6b3)Band24.begin(pos[now]);
   if(code==0xd6b4)Joint24.begin(pos[now]);
   now++;
  }
 }
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;

  if(e.role==37&&(z.line==4160||z.line==4648)){
   auto r=direct.v.at(a++);
   if(method==0xd6a1)r.feed(baseline);
   else if(method==0xd6b1)r.feed(Axis24);
   else if(method==0xd6b2)r.feed(Fold24);
   else if(method==0xd6b3)r.feed(Band24);
   else if(method==0xd6b4)r.feed(Joint24);
  }
  if(method==0xd6a1)return tape.score23<0>(baseline,e,z,scan);
  if(method==0xd6b1)return tape.score23<1>(Axis24,e,z,scan);
  if(method==0xd6b2)return tape.score23<1>(Fold24,e,z,scan);
  if(method==0xd6b3)return tape.score23<1>(Band24,e,z,scan);
  if(method==0xd6b4)return tape.score23<1>(Joint24,e,z,scan);
  throw runtime_error("unknown identity");
 }
 void update(int method,int y){
  if(method==0xd6a1)baseline.commit(y);
  else if(method==0xd6b1)Axis24.commit(y);
  else if(method==0xd6b2)Fold24.commit(y);
  else if(method==0xd6b3)Band24.commit(y);
  else if(method==0xd6b4)Joint24.commit(y);
 }
};
int main(int argc,char**argv){
 assert(argc==7||argc==8);setup();
 int mid[7]={65535,567,0xd6a1,0xd6b1,0xd6b2,0xd6b3,0xd6b4};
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

