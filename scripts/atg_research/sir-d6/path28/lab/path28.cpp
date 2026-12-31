#include "driver21.hpp"
#include "positions12.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"

#include "fwd28.hpp"
struct Machine{
 route21::Tape tape;
 fwd28::Model base;
 fwd28::Carry h;
 int last=-1;
 Machine(const string&root){
  base.load(root+"/path28/work/Raw28.bin",8792074739674553264ULL);
 }
 void reset(unsigned,int){h.reset();last=-1;}
 int next(int id,const Event&e,const Side&,int n){
  last=-1;
  if(e.role==37)return 512;
  if(id==65535)return e.u;
  if(id==567)return e.r;
  if(id!=0xd6f0)throw runtime_error("unexpected model");
  int g=st2::family[e.c],sub=prior16::task(g,e.role),left=0,right=0;
  auto*q=(prior16::obtain[g]?tape.data->extra:tape.data->kept).v.data()+tape.offset[n];
  for(int i=0;i<prior16::width[g];i++){
   if(q[i]==255)continue;
   int j=tape.t.start[g]+i;
   int a=tape.model[0][j][q[i]];
   int v=tape.t.rows[j].bias+tape.t.rows[j].m[sub]*a;
   if(tape.signs.mask[g][i]<0)right+=v;else left+=v;
  }
  last=e.c;
  return h.predict(base.get(last),e.u,clamp(left+right,-192,192),clamp(left-right,-192,192));
 }
 void update(int id,int y){if(last>=0)h.apply(base.get(last),y);}
};
int main(int argc,char**argv){
 assert(argc==7||argc==8);setup();
 int mid[3]={65535,567,0xd6f0};
 Meta item;ifstream in(argc==8?argv[7]:"work/check.txt");while(item.next(in)&&item.id!=stoi(argv[1])){}assert(in);
 Input f(item);Extra side(item);Machine m(argv[2]);m.tape.load(argv[2],item,f,argv[6]);string stem=argv[3];
 double score[3]{};uint64_t digest[3]{},payload[3]{},ep[3]{},epmove[3]{};
 ofstream packets(stem+".pack",ios::binary);int runs=0;
 for(unsigned i=0;i<f.n;){
  unsigned j=i+1;while(j<f.n&&f[j].seq==f[i].seq)j++;
  assert(f[i].seq==runs);runs++;vector<uint16_t>rows(j-i);
  for(int k=0;k<3;k++){
   int id=mid[k];m.reset(i,runs-1);Out w;
   for(unsigned t=i;t<j;t++){
    assert(bool(side[t].flag&32)==(t==i));
    int r=m.next(id,f[t],side[t],t),y=f[t].y;
    assert(r>=0&&r<=512);
    rows[t-i]=r;ep[k]+=f[t].role==37;epmove[k]+=f[t].role==37&&r!=512;
    if(r==512)w.bypass(y);else w.regular(y,r,nullptr);
    m.update(id,y);score[k]+=price[r][y];digest[k]=digest[k]*11400714819323198485ULL+unsigned(r);
   }
   w.finish();pricecheck::Read rd(w.buf);m.reset(i,runs-1);
   for(unsigned t=i;t<j;t++){
    Event e=f[t];e.y^=1;
    int r=m.next(id,e,side[t],t);assert(r==rows[t-i]);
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
 for(int k=0;k<3;k++)file<<mid[k]<<','<<f.n<<','<<runs<<','<<score[k]<<','<<payload[k]<<','<<digest[k]<<','<<ep[k]<<','<<epmove[k]<<'\n';
}

