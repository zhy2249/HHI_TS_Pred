#include "driver18.hpp"
#include "positions12.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"
struct Machine{
 pack17::Pair anchor;
 route18::Tape tape;int scan=0;
 direct18::Wave wide;
 direct18::Swift one;
 direct18::Byte light;
 vector<node5::Position> pos;
 positions12::Prepared direct;
 size_t a=0;
 int now=0;
 Machine(const string&path,const string&node):pos(node5::readnode(node)){
  anchor.prepare(path);
  one.prepare(path);wide.prepare(path);light.prepare(path);
 }
 void reset(unsigned begin,int f){
  a=direct.count.at(f);
  one.reset();wide.reset();light.reset();anchor.reset();
  now=lower_bound(pos.begin(),pos.end(),begin,[](auto&a,unsigned b){return a.at<b;})-pos.begin();
  assert(now<int(pos.size())&&pos[now].at==begin);
 }
 void enter(unsigned index,int code){scan=int(index);
  if(now<int(pos.size())&&pos[now].at==index){
   if(code==0xd691)anchor.begin(pos[now]);
   if(code==0xd696)one.begin(pos[now]);
   if(code==0xd694)wide.begin(pos[now]);
   if(code==0xd695)light.begin(pos[now]);
   now++;
  }
 }
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;

  if(e.role==37&&(z.line==4160||z.line==4648)){
   auto r=direct.v.at(a++);
   if(method==0xd691)r.feed(anchor);else if(method==0xd694)r.feed(wide);else if(method==0xd696)r.feed(one);else r.feed(light);
  }
  if(method==0xd691)return tape.predict(anchor,e,z,scan);
  if(method==0xd696)return tape.predict(one,e,z,scan);
  if(method==0xd694)return tape.predict(wide,e,z,scan);
  assert(method==0xd695);return tape.predict(light,e,z,scan);
 }
 void update(int method,int y){
  if(method==0xd691)anchor.commit(y);
  else if(method==0xd694)wide.commit(y);
  else if(method==0xd695)light.commit(y);
  else if(method==0xd696)one.commit(y);
 }
};
int main(int argc,char**argv){
 assert(argc==7||argc==8);setup();
 int mid[6]={65535,567,0xd691,0xd695,0xd694,0xd696};
 Meta item;ifstream in(argc==8?argv[7]:"work/check.txt");while(item.next(in)&&item.id!=stoi(argv[1])){}assert(in);
 Input f(item);Extra side(item);Machine m(argv[2],argv[4]);m.tape.load(argv[2],item,f,argv[6]);string stem=argv[3];m.direct.load12(argv[5],f,side);assert(m.direct.count.size()==1+size_t(item.frames));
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
   if(id==0xd691||id==0xd694||id==0xd695||id==0xd696)assert(m.a==m.direct.count.at(runs));
   rd.end();uint32_t header[]={unsigned(id),unsigned(w.buf.size())};
   packets.write((char*)header,8);packets.write((char*)w.buf.data(),w.buf.size());payload[k]+=8*w.buf.size();
  }
  i=j;
 }
 packets.close();assert(packets&&runs==item.frames);
 ofstream file(stem+".csv");file<<"id,n,frames,nominal,payload,digest,ep,converted\n"<<setprecision(16);
 for(int k=0;k<6;k++)file<<mid[k]<<','<<f.n<<','<<runs<<','<<score[k]<<','<<payload[k]<<','<<digest[k]<<','<<ep[k]<<','<<epmove[k]<<'\n';
}

