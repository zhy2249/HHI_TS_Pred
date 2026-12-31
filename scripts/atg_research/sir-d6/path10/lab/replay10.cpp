#include "flat10.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"
struct Machine{
 edge7::Flat9<false,false> anchor;
 edge7::Flat9<false,false> wide;
 edge7::Flat9<true,false> light;
 vector<node5::Position> pos;
 int now=0;
 Machine(const string&path,const string&node):pos(node5::readnode(node)){
  anchor.boot(path);anchor.net.read9(path+"/path9/work/F80.dat",0);
  wide.boot(path);light.boot(path);
 }
 void reset(unsigned begin){
  wide.reset();light.reset();anchor.reset();
  now=lower_bound(pos.begin(),pos.end(),begin,[](auto&a,unsigned b){return a.at<b;})-pos.begin();
  assert(now<int(pos.size())&&pos[now].at==begin);
 }
 void enter(unsigned index,int code){
  if(now<int(pos.size())&&pos[now].at==index){
   if(code==0xd689)anchor.begin(pos[now]);
   if(code==0xd68a)wide.begin(pos[now]);
   if(code==0xd65a)light.begin(pos[now]);
   now++;
  }
 }
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;
  if(method==0xd689)return anchor.query(e,z);
  if(method==0xd68a)return wide.query(e,z);
  assert(method==0xd65a);return light.query(e,z);
 }
 void update(int method,int y){
  if(method==0xd689)anchor.commit(y);
  else if(method==0xd68a)wide.commit(y);
  else if(method==0xd65a)light.commit(y);
 }
};
int main(int argc,char**argv){
 assert(argc==5);setup();
 int mid[5]={65535,567,0xd689,0xd65a,0xd68a};
 Meta item;ifstream in("work/check.txt");while(item.next(in)&&item.id!=stoi(argv[1])){}assert(in);
 Input f(item);Extra side(item);Machine m(argv[2],argv[4]);string stem=argv[3];
 double score[5]{};uint64_t digest[5]{},payload[5]{},ep[5]{},epmove[5]{};
 ofstream packets(stem+".pack",ios::binary);int runs=0;
 for(unsigned i=0;i<f.n;){
  unsigned j=i+1;while(j<f.n&&f[j].seq==f[i].seq)j++;
  assert(f[i].seq==runs);runs++;vector<uint16_t>rows(j-i);
  for(int k=0;k<5;k++){
   int id=mid[k];m.reset(i);Out w;
   for(unsigned t=i;t<j;t++){
    assert(bool(side[t].flag&32)==(t==i));
    m.enter(t,id);int r=m.next(id,f[t],side[t]),y=f[t].y;
    assert(r>=0&&r<=512);
    rows[t-i]=r;ep[k]+=f[t].role==37;epmove[k]+=f[t].role==37&&r!=512;
    if(r==512)w.bypass(y);else w.regular(y,r,nullptr);
    m.update(id,y);score[k]+=price[r][y];digest[k]=digest[k]*11400714819323198485ULL+unsigned(r);
   }
   w.finish();pricecheck::Read rd(w.buf);m.reset(i);
   for(unsigned t=i;t<j;t++){
    Event e=f[t];e.y^=1;
    m.enter(t,id);int r=m.next(id,e,side[t]);assert(r==rows[t-i]);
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

