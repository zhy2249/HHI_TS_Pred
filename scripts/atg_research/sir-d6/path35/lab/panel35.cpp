#include "driver21.hpp"
#include "positions12.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"

#include "reader34.hpp"
#include "tail35.hpp"
struct Coupled{
 test35::Run<4> p;
 gradient35::Learning state;
 special35::Fields path;
 int amount=0,secondary=0,method=0,row=0;
 int16_t kernel[6][34]{};
 void reset(){p.reset();state=gradient35::Learning();}
 void init(int n,const string&root){
  method=n;p.settings=batch35::plans[n?16:0];
  if(!n)p.weights.load(root+"/path34/work/R2p0.bin",11419222111338631622ULL);
  else p.weights.load(root+"/path35/work/P16e1.bin",59415038065638115ULL);
  if(n==2){
   ifstream f(root+"/path35/work/fit.i16",ios::binary);f.seekg(21*sizeof(kernel));f.read((char*)kernel,sizeof kernel);assert(f);
  }
 }
 int query(const Event&e,const Side&s){
  p.amount=amount;p.secondary=secondary;
  int q=p.query(e,s);
  if(which(e)<0)return q;
  int k=p.k,score=p.memory.partial;
  if(method==2){
   if(k==1)path.get(e,s,p);
   if(k>=2){
    path.set(e.u);score=0;
    for(int j=0;j<34;j++)score+=kernel[k-2][j]*path.feat[j];
   }
  }
  return row=state.prepare(special35::one,k,score,e.u,p.memory.current,p.weights.rates);
 }
 void commit(int y){
  p.commit(y);
  if(p.id>=0&&p.k>=0)state.post(special35::one,p.k,y,row);
 }
};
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
 replay23::Tape tape;
 int scan=0;
 fieldwire::Wrapper<4,4,false> ref;
 Coupled v[3];
 Machine(const string&path){
  ref.mode=2;ref.weights.load(path+"/path34/work/R2p0.bin",11419222111338631622ULL);
  for(int i=0;i<3;i++)v[i].init(i,path);
 }
 void reset(unsigned,int){ref.reset();for(auto&p:v)p.reset();}
 void enter(unsigned index,int){scan=index;}
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;
  if(method==0xd752)return tape.score23<1>(ref,e,z,scan);
  assert(method>=0xd761&&method<=0xd763);
  return tape.score23<1>(v[method-0xd761],e,z,scan);
 }
 void update(int method,int y){if(method==0xd752)ref.commit(y);else if(method!=65535&&method!=567)v[method-0xd761].commit(y);}
};
int main(int argc,char**argv){
 assert(argc==5);setup();
 int mid[6]={65535,567,0xd752,0xd761,0xd762,0xd763};
 Meta item;ifstream in("work/"+string(argv[1])+".txt");while(item.next(in)&&item.id!=stoi(argv[2])){}assert(in);
 Input f(item);Extra side(item);Machine m(argv[4]);m.tape.load(argv[4],item,f,string(argv[4])+"/path16/work/ctckeys/"+studio17::pad(item.id));string stem=argv[3];
 double score[6]{};uint64_t digest[6]{},payload[6]{},ep[6]{},epmove[6]{};
 ofstream packets(stem+".pack",ios::binary);int runs=0;
 for(unsigned i=0;i<f.n;){
  unsigned j=i+1;while(j<f.n&&f[j].seq==f[i].seq)j++;
  assert(f[i].seq==runs);runs++;vector<uint16_t>rows(j-i);
  for(int k=0;k<6;k++){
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
   assert(epmove[k]==0);
   rd.end();uint32_t header[]={unsigned(id),unsigned(w.buf.size())};
   packets.write((char*)header,8);packets.write((char*)w.buf.data(),w.buf.size());payload[k]+=8*w.buf.size();
  }
  i=j;
 }
 packets.close();assert(packets&&runs==item.frames);
 ofstream file(stem+".csv");file<<"id,n,frames,nominal,payload,digest,ep,converted\n"<<setprecision(16);
 for(int k=0;k<6;k++)file<<mid[k]<<','<<f.n<<','<<runs<<','<<score[k]<<','<<payload[k]<<','<<digest[k]<<','<<ep[k]<<','<<epmove[k]<<'\n';
}

