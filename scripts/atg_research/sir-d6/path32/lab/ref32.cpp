#define main initial32
#include "blend32.cpp"
#undef main
namespace projection32 {
using namespace blend32;
struct Ridge {
 double cost=0;
 double h[30][30]{},g[30]{},acts[30]{};
 void add(const blend32::Keys&v,int y,int q,const int16_t*z) {
  double p=(q+.5)/512;double a=y-p;
  const double t=M_LN2/16384.;
  int start=0;while(start<20&&pull29::priorT.start[start+1]<=v.a[0]/64)start++;
  int base=pull29::priorT.start[start];
  for(int i=0;i<v.n;i++){
   int j=v.a[i]/64-base;assert(j>=0&&j<30);
   double d=v.m[i]*z[v.a[i]]*t;
   g[j]+=a*d;acts[j]+=1.;
   if(!d)continue;
   double f=p*(1-p)*d*t;
   for(int k=0;k<=i;k++){
    int l=v.a[k]/64-base;
    h[j][l]+=f*v.m[k]*z[v.a[k]];
   }
  }
 }
};
struct Unit{
 int16_t x[354*64]{};
 blend32::Reader::Model state;
 void reset(){state.reset();memset(x,0,sizeof x);}
 int step(int s,int z,int m,const Event&e,const delta30::Key&k){
  int q;int c=clamp(z,-192,192);s=clamp(s,-192,192);
  if(!m)return prior16::predict(e.u,s);
  blend32::Reader::Model::Temporary t;
  q=state.predict(t,e.role,blend32::full,e.c,k,e.u,s,c,e.extra.quality,e.lw,e.lh,e.depth);
  state.commit(t,e.role,blend32::full.fixed.get(e.c),e.y,s);
  return q;
 }
};
struct Option{
 string id;int model,bit,step;
 int code[354];
};
struct Award:Unit{
 Measure charge;int frames=0;long long count=0,changed=0,nc=0,clipped=0,first=0;
 void begin(){
  if(frames){charge.flush();if(frames==1)first=charge.total;}
  reset();frames++;
 }
 int read(const blend32::Keys&a,const Option&opt,const Event&e,const delta30::Key&key){
  int ids[30],signs[30],rates[30],n=0;
  int u=0,w=0;
  for(int j=0;j<a.n;j++){
   int k=a.a[j];int rate=opt.code[k>>6];if(rate<0)continue;
   int h=x[k]*(1<<opt.step);
   u+=a.m[j]*h;w+=a.c[j]*h;
   ids[n]=k;signs[n]=a.m[j];rates[n]=rate;n++;
  }
  int s=blend32::sym(a.sum*256+u,8),c=blend32::sym(a.contrast*256+w,8);
  int q=step(s,c,opt.model,e,key);
  if(opt.id=="S22")fprintf(stderr,"%d %d %d %d %d %d %d %d\n",e.c,e.u,clamp(s,-192,192),clamp(c,-192,192),q,e.y,a.n,n);charge.post(q,e.y,frames==1,false);
  count+=n;changed+=u!=0;nc+=n>0;
  int err=1024*e.y-2*q-1;int bound=1<<(opt.bit-1);
  for(int j=0;j<n;j++){
   int ix=ids[j];int old=x[ix];int decision=max(0,1+a.power+opt.step-rates[j]);
   int delta=blend32::sym(err,decision);
   int z=old-blend32::sym(old,10)+signs[j]*delta;
   clipped+=z< -bound||z>=bound;
   x[ix]=clamp(z,-bound,bound-1);
  }
  return q;
 }
};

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
