from thirtytwo import *
def writer():
 s=(lab32/'adj32.cpp').read_text()
 s=s[:s.index('void run(string part,string tag)')]
 s=s.replace(' long long count',' long long count').replace(' void read(const blend32::Keys',' int read(const blend32::Keys')
 s=s.replace('   x[ix]=clamp(z,-bound,bound-1);\n  }\n }','   x[ix]=clamp(z,-bound,bound-1);\n  }\n  return q;\n }')
 assert 'return q;\n }\n};\n' in s
 s+=r'''
}
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"
namespace projection32{
void encode(string part,int id,string dest){
 setup();pull29::load();blend32::full.load("path30/work/Slim30.bin",4232266631994003532ULL);
 vector<Option>arms;ifstream inp("path32/work/project.txt");Option o;
 while(inp>>o.id>>o.model>>o.bit>>o.step){
  for(int&v:o.code)inp>>v;assert(inp);
  if(o.id=="S0"||o.id=="S22"||o.id=="SF"||o.id=="SU")arms.push_back(o);
 }
 assert(arms.size()==4&&arms[0].id=="S0"&&arms[1].id=="S22"&&arms[2].id=="SF"&&arms[3].id=="SU");
 auto src=files(part);auto item=*find_if(src.begin(),src.end(),[&](auto&m){return m.id==id;});
 ::Input x(item);Extra ext(item);run16::Tape tape;tape.load(".",item,x,"path16/work/keys/"+pad(id));
 vector<Award>v(4);int modes[]={65535,0xd721,0xd741,0xd742,0xd743};int frames=0;
 ofstream file(dest+".pack",ios::binary);
 Measure base;uint64_t payload[5]{};
 for(int j=0;j<x.n;){
  int last=j+1;while(last<x.n&&x[last].seq==x[j].seq)last++;
  assert(frames==x[j].seq);frames++;
  vector<Out>writer(5);
  for(auto&u:v)u.begin();
  for(int i=j;i<last;i++){
   auto&e=x[i];int y=e.y;
   base.post(e.role==37?512:e.u,y,!j,e.role==37);
   if(e.role==37){
    for(auto&f:writer)f.bypass(y);
    for(auto&u:v)u.charge.post(512,y,!j,true);continue;
   }
   writer[0].regular(y,e.u,nullptr);
   blend32::Keys a;a.bind(e,tape,i);delta30::Key key{};
   auto*s=ext[i].val;
   if(united30::coeff(e.role))key.coefficient(s[2],s[3],s[6],s[7],s[8],s[12],s[14],s[15]);
   else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
   for(int k=0;k<4;k++)writer[k+1].regular(y,v[k].read(a,arms[k],e,key),nullptr);
  }
  for(int k=0;k<5;k++){
   writer[k].finish();auto&bytes=writer[k].buf;
   uint32_t hdr[]={unsigned(modes[k]),unsigned(bytes.size())};file.write((char*)hdr,8);file.write((char*)bytes.data(),bytes.size());payload[k]+=bytes.size()*8;
  }
  j=last;base.flush();
 }
 file.close();assert(file&&frames==item.frames);
 for(auto&u:v)u.begin();
 ofstream data(dest+".csv");data<<"id,n,frames,digest,payload,nominal,ep,converted\n"<<setprecision(17);
 for(int k=0;k<5;k++){
  auto&g=k?v[k-1].charge:base;
  assert(g.total==payload[k]);
  data<<modes[k]<<','<<x.n<<','<<frames<<','<<g.digest<<','<<g.total<<','<<g.cost<<','<<item.ep<<",0\n";
 }
}
}
int main(int argc,char**argv){assert(argc==4);projection32::encode(argv[1],stoi(argv[2]),argv[3]);}
'''
 put(lab32/'write32.cpp',s)
if __name__=='__main__':writer()
