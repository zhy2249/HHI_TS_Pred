#include "spectrum.hpp"
using namespace p5;
int main(int argc,char**argv){
 assert(argc==2);int i=stoi(argv[1]);Meta m{};
 for(auto tag:{"train","select"})for(auto&z:files(tag))if(z.id==i)m=z;
 assert(m.id==i&&m.frames>0);auto data=fetch5<Entry>(m,"j");auto marks=marks::load(m);
 ostringstream loc;loc<<"path5/work/capture/"<<setw(3)<<setfill('0')<<i<<"/";
 ifstream pos(loc.str()+"site5.raw",ios::binary),ord(loc.str()+"map5.raw",ios::binary),inp(loc.str()+"predict5.raw",ios::binary);
 assert(inp&&pos&&ord);
 vector<Surface>v;size_t size=0;int planes=0;Band z;
 while(inp.read((char*)&z,sizeof z)){
  assert(z.id>0&&z.id<int(1e7)&&z.w>0&&z.h>0);
  if(v.size()<=size_t(z.id))v.resize(z.id+16);
  auto&c=v[z.id];assert(!c.b.id);c.b=z;c.p.resize(z.w*z.h);
  inp.read((char*)c.p.data(),c.p.size()*2);assert(inp);
  size+=z.w*z.h;double e=0;for(int a:c.p)e+=double(a)*a;
  c.norm=sqrt(e/(z.w*z.h));planes++;
 }
 assert(inp.eof());vector<Pack>out(data.size());
 int idx=0,sites=0,raw=0,r=0,miss=0,mismatch=0;
 uint32_t pair[2]{};Surface empty;
 for(size_t j=0;j<data.size();j++){
  auto&e=data[j];
  if(e.sign()){
   ord.read((char*)pair,8);assert(ord);
   assert(pair[0]==marks.at(idx).tu);idx++;r=pair[1];
  }else if(e.starts()){
   pos.read((char*)pair,8);assert(pos);
   assert(pair[1]==unsigned(e.x+256*e.y));r=pair[0];sites++;
  }
  assert(r>0);auto&g=size_t(r)<v.size()?v[r]:empty;
  auto q=g.project(e);miss+=!q.valid();mismatch+=q.valid()&&e.inter()!=q.inter();raw+=e.sign()&&q.valid();
  out[j]=q;
 }
 assert(pos.peek()==EOF&&ord.peek()==EOF&&idx==int(marks.size()));
 save5(path5(i,"s"),out.data(),out.size()*sizeof(Pack));
 cout<<m.id<<' '<<m.frames<<' '<<planes<<' '<<size<<' '<<sites<<' '<<data.size()<<' '<<miss<<' '<<mismatch<<' '<<raw<<'\n';
}
